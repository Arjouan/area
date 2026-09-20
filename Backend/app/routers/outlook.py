from fastapi import APIRouter, Request, Depends
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.token import get_current_user
from app.schemas.users import UserRead
from app.services.microsoft.outlook import actions as outlook_actions
from app.services.microsoft.outlook import reactions as outlook_reactions
from app.services.microsoft.outlook import subscription as outlook_subscription
from app.models.users import User
from app.models.settings import AppSettings
from app.core.executors import reaction
from app.schemas.outlook import OutlookSubscriptionCreate, OutlookSendEmail
from app.core.config import settings

router = APIRouter(prefix="/microsoft/outlook", tags=["outlook"])

processed_messages = set()
MAX_PROCESSED_MESSAGES = 1000


@router.post("/subscribe")
async def subscribe_outlook_inbox(
    payload: OutlookSubscriptionCreate,
    current_user: UserRead = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Subscribe to Outlook email notifications (new emails).
    
    Args:
        payload: OutlookSubscriptionCreate with optional mailbox_folder
    """
    user = db.query(User).filter(User.email == current_user.email).first()
    if not user or not user.microsoft_user_token:
        return {"status": "error", "message": "Connect Microsoft account first."}

    external_server_url = settings.server_external_address
    notification_url = f"{external_server_url}/microsoft/outlook/webhook"

    try:
        subscription = await outlook_subscription.create_user_subscription(
            db=db,
            user=user,
            notification_url=notification_url,
            mailbox_folder=payload.mailbox_folder or "inbox"
        )
        return {"status": "created", "subscription": subscription}
    except ValueError as e:
        return {"status": "error", "message": str(e)}


@router.get("/subscriptions")
async def list_outlook_subscriptions(
    current_user: UserRead = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all Outlook subscriptions for the current user."""
    user = db.query(User).filter(User.email == current_user.email).first()
    if not user:
        return {"subscriptions": []}

    db.refresh(user)
    subscriptions = await outlook_subscription.list_user_subscriptions(db, user)
    return {"subscriptions": subscriptions}


@router.delete("/subscriptions/{subscription_id}")
async def delete_outlook_subscription(
    subscription_id: str,
    current_user: UserRead = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete an Outlook subscription."""
    user = db.query(User).filter(User.email == current_user.email).first()
    if not user or not user.microsoft_user_token:
        return {"status": "error", "message": "No subscription found."}

    try:
        await outlook_subscription.delete_user_subscription(
            db=db,
            user=user,
            subscription_id=subscription_id
        )
        return {"status": "deleted", "subscription_id": subscription_id}
    except ValueError as e:
        return {"status": "error", "message": str(e)}


@router.post("/webhook")
async def outlook_webhook(request: Request, db: Session = Depends(get_db)):
    """Handle Outlook webhook notifications for new emails."""
    validation_token = request.query_params.get("validationToken")
    if validation_token:
        print(f"[Outlook Webhook] Validation request received")
        return PlainTextResponse(content=validation_token, status_code=200)

    try:
        body = await request.json()
        notifications = body.get("value", [])
        
        print(f"[Outlook Webhook] Received {len(notifications)} notification(s)")
        
        for notification in notifications:
            subscription_id = notification.get("subscriptionId")
            resource_data = notification.get("resourceData", {})
            client_state = notification.get("clientState")

            user = await outlook_subscription.get_user_by_subscription_id(db, subscription_id)
            if not user:
                print(f"[Outlook Webhook] No user found for subscription {subscription_id}")
                continue

            if not outlook_subscription.validate_client_state(user, subscription_id, client_state):
                print(f"[Outlook Webhook] Invalid client_state for subscription {subscription_id}")
                continue

            message_id = resource_data.get("id")
            if not message_id:
                print(f"[Outlook Webhook] No message ID in notification")
                continue

            if message_id in processed_messages:
                print(f"[Outlook Webhook] Skipping duplicate notification for message {message_id}")
                continue

            processed_messages.add(message_id)
            if len(processed_messages) > MAX_PROCESSED_MESSAGES:
                for _ in range(MAX_PROCESSED_MESSAGES // 2):
                    processed_messages.pop()
            
            print(f"[Outlook Webhook] Processing new email: {message_id} for user {user.email}")
            try:
                email_data = await outlook_actions.get_message_details(
                    user.microsoft_user_token,
                    message_id
                )
                payload = outlook_reactions.build_action_payload(email_data)
                user_subscriptions = user.microsoft_subscriptions or {}
                outlook_subs = user_subscriptions.get("outlook", [])
                action_type = "email_received"
                folder = "inbox"
                for sub in outlook_subs:
                    if sub.get("subscription_id") == subscription_id:
                        folder = sub.get("mailbox_folder", "inbox")
                        if folder.lower() == "sentitems":
                            action_type = "email_sent"
                        else:
                            action_type = "email_received"
                        break
                
                print(f"[Outlook Webhook] Triggering action '{action_type}' for email from {payload['sender_email']}: {payload['subject']}")
                await reaction(db, action_type, {"subscription_id": subscription_id, "mailbox_folder": folder}, payload)
            except Exception as e:
                print(f"[Outlook Webhook] Error fetching message details: {e}")
                continue
        return {"status": "ok"}
    except Exception as e:
        print(f"[Outlook Webhook] Error processing webhook: {e}")
        return {"status": "error", "message": str(e)}

@router.post("/reply/{message_id}")
async def reply_to_email(
    message_id: str,
    reply_text: str,
    reply_all: bool = False,
    current_user: UserRead = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Reply to an email message."""
    user = db.query(User).filter(User.email == current_user.email).first()
    if not user or not user.microsoft_user_token:
        return {"status": "error", "message": "Connect Microsoft account first."}

    try:
        await outlook_actions.send_reply(
            user.microsoft_user_token,
            message_id,
            reply_text,
            reply_all
        )
        return {"status": "reply_sent", "message_id": message_id}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@router.post("/send-email")
async def send_email(
    payload: OutlookSendEmail,
    current_user: UserRead = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Send a new email via Outlook."""
    user = db.query(User).filter(User.email == current_user.email).first()
    if not user or not user.microsoft_user_token:
        return {"status": "error", "message": "Connect Microsoft account first."}

    try:
        result = await outlook_reactions.send_email(
            access_token=user.microsoft_user_token,
            to_recipients=payload.to_recipients,
            subject=payload.subject,
            body=payload.body,
            body_type=payload.body_type
        )
        return result
    except Exception as e:
        return {"status": "error", "message": str(e)}
