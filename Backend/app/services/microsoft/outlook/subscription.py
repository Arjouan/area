"""Outlook subscription management functions."""
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import flag_modified
import json
from datetime import datetime, timedelta

from app.models.users import User
from app.services.microsoft.outlook import actions as outlook_actions
from app.models.areas import Area


async def create_user_subscription(
    db: Session,
    user: User,
    notification_url: str,
    mailbox_folder: str = "inbox"
) -> Dict[str, Any]:
    """Create an Outlook subscription and store it in user's data.
    
    Args:
        db: Database session
        user: User object
        notification_url: Webhook URL for notifications
        mailbox_folder: Email folder to monitor (default: inbox)
        
    Returns:
        Subscription data from Graph API
    """
    access_token = user.microsoft_user_token
    if not access_token:
        raise ValueError("Missing Microsoft access token")

    subscription = await outlook_actions.create_subscription(
        access_token,
        notification_url,
        mailbox_folder=mailbox_folder,
    )
    
    subscriptions = user.microsoft_subscriptions or {}
    if "outlook" not in subscriptions:
        subscriptions["outlook"] = []
    
    subscriptions["outlook"].append({
        "subscription_id": subscription.get("id"),
        "client_state": subscription.get("clientState"),
        "resource": subscription.get("resource"),
        "notification_url": notification_url,
        "mailbox_folder": mailbox_folder,
        "expires_at": subscription.get("expirationDateTime"),
    })
    
    user.microsoft_subscriptions = subscriptions
    flag_modified(user, "microsoft_subscriptions")
    db.commit()
    db.refresh(user)
    
    return subscription


async def delete_user_subscription(
    db: Session,
    user: User,
    subscription_id: str
) -> None:
    """Delete an Outlook subscription.
    
    Args:
        db: Database session
        user: User object
        subscription_id: The subscription ID to delete
    """
    access_token = user.microsoft_user_token
    if not access_token:
        raise ValueError("Missing Microsoft access token")
    
    await outlook_actions.delete_subscription(access_token, subscription_id)

    subscriptions = user.microsoft_subscriptions or {}
    if "outlook" in subscriptions:
        subscriptions["outlook"] = [
            sub for sub in subscriptions["outlook"]
            if sub.get("subscription_id") != subscription_id
        ]
        user.microsoft_subscriptions = subscriptions
        flag_modified(user, "microsoft_subscriptions")

        # Delete any Areas that reference this subscription (email_received/email_sent)
        try:
            areas_using_sub = db.query(Area).filter(Area.user_id == user.id, Area.action.in_(["email_received", "email_sent"]) ).all()
            for a in areas_using_sub:
                try:
                    if a.action_config and a.action_config.get("subscription_id") == subscription_id:
                        db.delete(a)
                except Exception:
                    continue
        except Exception as e:
            print(f"[Outlook Subscription] Error while deleting dependent areas: {e}")

        db.commit()
        db.refresh(user)


async def list_user_subscriptions(
    db: Session,
    user: User
) -> List[Dict[str, Any]]:
    """List all Outlook subscriptions for a user.
    
    Args:
        db: Database session
        user: User object
        
    Returns:
        List of stored subscription metadata
    """
    subscriptions = user.microsoft_subscriptions or {}
    return subscriptions.get("outlook", [])


async def get_user_by_subscription_id(
    db: Session,
    subscription_id: str
) -> Optional[User]:
    """Find user who owns a specific Outlook subscription.
    
    Args:
        db: Database session
        subscription_id: The subscription ID to search for
        
    Returns:
        User object or None if not found
    """
    # Query users whose microsoft_subscriptions contains this subscription_id
    users = db.query(User).filter(
        User.microsoft_subscriptions.isnot(None)
    ).all()
    
    for user in users:
        outlook_subs = user.microsoft_subscriptions.get("outlook", [])
        for sub in outlook_subs:
            if sub.get("subscription_id") == subscription_id:
                return user
    
    return None


def validate_client_state(user: User, subscription_id: str, client_state: str) -> bool:
    """Validate that the client_state matches the stored value.
    
    Args:
        user: User object
        subscription_id: The subscription ID
        client_state: The client_state from the webhook notification
        
    Returns:
        True if valid, False otherwise
    """
    subscriptions = user.microsoft_subscriptions or {}
    outlook_subs = subscriptions.get("outlook", [])
    
    for sub in outlook_subs:
        if sub.get("subscription_id") == subscription_id:
            return sub.get("client_state") == client_state
    
    return False


async def renew_subscription(
    db: Session,
    user: User,
    subscription_id: str
) -> Dict[str, Any]:
    """Renew an expiring Outlook subscription.
    
    Args:
        db: Database session
        user: User object
        subscription_id: The subscription ID to renew
        
    Returns:
        Updated subscription data from Graph API
    """
    access_token = user.microsoft_user_token
    if not access_token:
        raise ValueError("Missing Microsoft access token")
    
    renewed_subscription = await outlook_actions.renew_subscription(access_token, subscription_id)    
    subscriptions = user.microsoft_subscriptions or {}
    if "outlook" in subscriptions:
        for sub in subscriptions["outlook"]:
            if sub.get("subscription_id") == subscription_id:
                sub["expires_at"] = renewed_subscription.get("expirationDateTime")
                break

        user.microsoft_subscriptions = subscriptions
        flag_modified(user, "microsoft_subscriptions")
        db.commit()
        db.refresh(user)
    
    return renewed_subscription


async def check_and_renew_expiring_subscriptions(db: Session) -> None:
    """Check all users for expiring subscriptions and renew them.
    
    This should be called periodically (e.g., daily) to keep subscriptions active.
    
    Args:
        db: Database session
    """
    # Get all users with Microsoft subscriptions
    users = db.query(User).filter(
        User.microsoft_subscriptions.isnot(None),
        User.microsoft_user_token.isnot(None)
    ).all()
    
    now = datetime.utcnow()
    renewal_threshold = now + timedelta(hours=24)
    
    for user in users:
        subscriptions = user.microsoft_subscriptions or {}
        outlook_subs = subscriptions.get("outlook", [])
        
        for sub in outlook_subs:
            expires_at_str = sub.get("expires_at")
            if not expires_at_str:
                continue
            
            try:
                expires_at = datetime.fromisoformat(expires_at_str.replace("Z", "+00:00"))
                expires_at = expires_at.replace(tzinfo=None)  # Make naive for comparison
                
                if expires_at < renewal_threshold:
                    subscription_id = sub.get("subscription_id")
                    print(f"[Outlook Subscription] Renewing subscription {subscription_id} for user {user.email} (expires {expires_at})")
                    
                    try:
                        await renew_subscription(db, user, subscription_id)
                        print(f"[Outlook Subscription] Successfully renewed {subscription_id}")
                    except Exception as e:
                        print(f"[Outlook Subscription] Failed to renew {subscription_id}: {e}")
                        
            except Exception as e:
                print(f"[Outlook Subscription] Error processing subscription: {e}")
