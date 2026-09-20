from typing import Any, Dict, List
import httpx

GRAPH_BASE_URL = "https://graph.microsoft.com/v1.0"

def build_action_payload(email_data: Dict[str, Any]) -> Dict[str, Any]:
    """Build payload for Outlook email trigger.
    
    Args:
        email_data: Raw email data from Graph API
        
    Returns:
        Formatted payload with email information for reaction templates
    """
    sender = email_data.get("from", {}).get("emailAddress", {})
    sender_name = sender.get("name", "Unknown")
    sender_email = sender.get("address", "unknown@example.com")
    to_recipients = email_data.get("toRecipients", [])
    to_emails = [r.get("emailAddress", {}).get("address") for r in to_recipients]
    received_time = email_data.get("receivedDateTime", "")
    has_attachments = email_data.get("hasAttachments", False)
    importance = email_data.get("importance", "normal")
    
    return {
        "message_id": email_data.get("id", ""),
        "subject": email_data.get("subject", "(No Subject)"),
        "sender_name": sender_name,
        "sender_email": sender_email,
        "to_emails": to_emails,
        "body_preview": email_data.get("bodyPreview", ""),
        "received_at": received_time,
        "is_read": email_data.get("isRead", False),
        "has_attachments": has_attachments,
        "importance": importance,
        "conversation_id": email_data.get("conversationId", ""),
        "web_link": email_data.get("webLink", ""),
    }

async def send_email(
    access_token: str,
    to_recipients: List[str],
    subject: str,
    body: str,
    body_type: str = "Text"
) -> Dict[str, Any]:
    """Send a new email message.
    
    Args:
        access_token: User's Microsoft access token
        to_recipients: List of recipient email addresses
        subject: Email subject
        body: Email body content
        body_type: "Text" or "HTML" (default: "Text")
        
    Returns:
        Sent message details from Graph API
    """
    # Build recipients list
    recipients = [
        {"emailAddress": {"address": email}}
        for email in to_recipients
    ]
    
    message_payload = {
        "message": {
            "subject": subject,
            "body": {
                "contentType": body_type,
                "content": body
            },
            "toRecipients": recipients
        },
        "saveToSentItems": True
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{GRAPH_BASE_URL}/me/sendMail",
            headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json",
            },
            json=message_payload,
            timeout=10.0,
        )
    
    if response.status_code != 202:
        error_detail = response.text
        error_json_detail = None
        try:
            error_json = response.json()
            error_json_detail = error_json
            error_detail = error_json.get("error", {}).get("message", response.text)
        except Exception:
            pass
        print(f"Send email failed: {response.status_code} - {error_detail}")
        print(f"Full error response: {error_json_detail}")
        response.raise_for_status()
    
    return {"status": "sent", "to": to_recipients, "subject": subject}
