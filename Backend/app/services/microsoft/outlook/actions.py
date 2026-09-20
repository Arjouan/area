import secrets
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List

import httpx

GRAPH_BASE_URL = "https://graph.microsoft.com/v1.0"


def build_subscription_payload(notification_url: str, mailbox_folder: str = "inbox") -> Dict[str, Any]:
    """Build subscription payload for Outlook email monitoring.
    
    Args:
        notification_url: Public HTTPS URL for webhook notifications
        mailbox_folder: Folder to monitor - "inbox", "sentitems", or folder ID
    """
    expiration = datetime.now(timezone.utc) + timedelta(hours=72)
    if mailbox_folder.lower() == "inbox":
        resource = "me/mailFolders('inbox')/messages"
    elif mailbox_folder.lower() == "sentitems":
        resource = "me/mailFolders('sentitems')/messages"
    else:
        resource = f"me/mailFolders('{mailbox_folder}')/messages"
    
    return {
        "changeType": "created",
        "notificationUrl": notification_url,
        "resource": resource,
        "expirationDateTime": expiration.isoformat(),
        "clientState": secrets.token_urlsafe(16),
    }


async def create_subscription(
    access_token: str,
    notification_url: str,
    mailbox_folder: str = "inbox"
) -> Dict[str, Any]:
    """Create a Graph API subscription for Outlook email notifications."""
    payload = build_subscription_payload(notification_url, mailbox_folder=mailbox_folder)

    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{GRAPH_BASE_URL}/subscriptions",
            headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=10.0,
        )
    if response.status_code != 201:
        error_detail = response.text
        try:
            error_json = response.json()
            error_detail = error_json.get("error", {}).get("message", response.text)
        except Exception:
            pass
        print(f"Outlook subscription failed: {response.status_code} - {error_detail}")
        response.raise_for_status()
    
    data = response.json()
    data["clientState"] = payload["clientState"]
    return data


async def delete_subscription(access_token: str, subscription_id: str) -> None:
    """Delete an Outlook subscription."""
    async with httpx.AsyncClient() as client:
        response = await client.delete(
            f"{GRAPH_BASE_URL}/subscriptions/{subscription_id}",
            headers={
                "Authorization": f"Bearer {access_token}",
            },
            timeout=10.0,
        )
    if response.status_code not in (202, 204):
        response.raise_for_status()


async def list_subscriptions(access_token: str) -> List[Dict[str, Any]]:
    """List all active subscriptions."""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{GRAPH_BASE_URL}/subscriptions",
            headers={
                "Authorization": f"Bearer {access_token}",
                "Accept": "application/json",
            },
            timeout=10.0,
        )
    response.raise_for_status()
    data = response.json()
    return data.get("value", [])


async def get_message_details(access_token: str, message_id: str) -> Dict[str, Any]:
    """Get detailed information about a specific email message.
    
    Args:
        access_token: User's Microsoft access token
        message_id: The ID of the email message
        
    Returns:
        Message details from Graph API
    """
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{GRAPH_BASE_URL}/me/messages/{message_id}",
            headers={
                "Authorization": f"Bearer {access_token}",
                "Accept": "application/json",
            },
            timeout=10.0,
        )
    response.raise_for_status()
    return response.json()

async def send_reply(
    access_token: str,
    message_id: str,
    reply_text: str,
    reply_all: bool = False
) -> None:
    """Send a reply to an email message.
    
    Args:
        access_token: User's Microsoft access token
        message_id: The ID of the email to reply to
        reply_text: The text content of the reply
        reply_all: If True, reply to all recipients
    """
    endpoint = "replyAll" if reply_all else "reply"
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{GRAPH_BASE_URL}/me/messages/{message_id}/{endpoint}",
            headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json",
            },
            json={
                "comment": reply_text
            },
            timeout=10.0,
        )
    response.raise_for_status()


async def renew_subscription(access_token: str, subscription_id: str) -> Dict[str, Any]:
    """Renew an existing Outlook subscription to extend its expiration.
    
    Args:
        access_token: User's Microsoft access token
        subscription_id: The subscription ID to renew
        
    Returns:
        Updated subscription data from Graph API
    """
    # Extend by another 3 days (max allowed for Outlook)
    expiration = datetime.now(timezone.utc) + timedelta(hours=72)
    
    async with httpx.AsyncClient() as client:
        response = await client.patch(
            f"{GRAPH_BASE_URL}/subscriptions/{subscription_id}",
            headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json",
            },
            json={
                "expirationDateTime": expiration.isoformat()
            },
            timeout=10.0,
        )
    
    if response.status_code != 200:
        error_detail = response.text
        try:
            error_json = response.json()
            error_detail = error_json.get("error", {}).get("message", response.text)
        except Exception:
            pass
        print(f"Outlook subscription renewal failed: {response.status_code} - {error_detail}")
        response.raise_for_status()
    
    return response.json()
