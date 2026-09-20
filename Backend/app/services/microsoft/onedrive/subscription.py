"""OneDrive subscription management functions."""
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import flag_modified
import json

from app.models.users import User
from app.services.microsoft.onedrive import actions as onedrive_actions
from app.models.areas import Area


async def create_user_subscription(
    db: Session,
    user: User,
    notification_url: str,
    folder_path: str = "root"
) -> Dict[str, Any]:
    """Create a OneDrive subscription and store it in user's data.
    
    Args:
        db: Database session
        user: User object
        notification_url: Webhook URL for notifications
        folder_path: OneDrive folder path (default: root)
        
    Returns:
        Subscription data from Graph API
    """
    access_token = user.microsoft_user_token
    if not access_token:
        raise ValueError("Missing Microsoft access token")
    
    # If we already have a stored subscription for this folder, reuse it.
    # This prevents creating duplicate Graph subscriptions when the
    # client retries the request or creates the same area twice.
    subscriptions = user.microsoft_subscriptions or {}
    onedrive_subs = subscriptions.get("onedrive", [])
    for sub in onedrive_subs:
        if sub.get("folder_path") == folder_path:
            # return a shape similar to Graph's response so callers can
            # use subscription.get("id") and subscription.get("clientState")
            return {
                "id": sub.get("subscription_id"),
                "clientState": sub.get("client_state"),
                "resource": sub.get("resource"),
                "expirationDateTime": sub.get("expires_at"),
            }

    # Create subscription in Microsoft Graph
    subscription = await onedrive_actions.create_subscription(
        access_token,
        notification_url,
        folder_path=folder_path,
    )
    
    # Store subscription metadata in user's microsoft_subscriptions
    subscriptions = user.microsoft_subscriptions or {}
    if "onedrive" not in subscriptions:
        subscriptions["onedrive"] = []

    subscriptions["onedrive"].append({
        "subscription_id": subscription.get("id"),
        "client_state": subscription.get("clientState"),
        "resource": subscription.get("resource"),
        "notification_url": notification_url,
        "folder_path": folder_path,
        "expires_at": subscription.get("expirationDateTime"),
    })
    
    # Update the user's subscriptions and mark as modified
    user.microsoft_subscriptions = subscriptions
    flag_modified(user, "microsoft_subscriptions")
    db.commit()
    db.refresh(user)
    
    return subscription


def list_user_subscriptions(user: User) -> List[Dict[str, Any]]:
    """List all OneDrive subscriptions for a user.
    
    Args:
        user: User object
        
    Returns:
        List of subscription metadata
    """
    subscriptions = user.microsoft_subscriptions or {}
    return subscriptions.get("onedrive", [])


async def delete_user_subscription(
    db: Session,
    user: User,
    subscription_id: str
) -> None:
    """Delete a OneDrive subscription from Graph API and user's data.
    
    Args:
        db: Database session
        user: User object
        subscription_id: Subscription ID to delete
    """
    access_token = user.microsoft_user_token
    if not access_token:
        raise ValueError("Missing Microsoft access token")
    
    # Delete from Microsoft Graph
    await onedrive_actions.delete_subscription(access_token, subscription_id)

    # Remove from user's stored subscriptions
    subscriptions = user.microsoft_subscriptions or {}
    onedrive_subs = subscriptions.get("onedrive", [])
    subscriptions["onedrive"] = [
        s for s in onedrive_subs 
        if s.get("subscription_id") != subscription_id
    ]

    # Update the user's subscriptions and mark as modified
    user.microsoft_subscriptions = subscriptions
    flag_modified(user, "microsoft_subscriptions")

    # Delete any Areas that reference this subscription
    try:
        areas_using_sub = db.query(Area).filter(Area.user_id == user.id, Area.action == "onedrive_new_file").all()
        for a in areas_using_sub:
            try:
                if a.action_config and a.action_config.get("subscription_id") == subscription_id:
                    db.delete(a)
            except Exception:
                # ignore malformed action_config
                continue
    except Exception as e:
        # best-effort: log and continue
        print(f"[OneDrive Subscription] Error while deleting dependent areas: {e}")

    db.commit()
    db.refresh(user)


def find_subscription_owner(
    db: Session,
    subscription_id: str,
    client_state: str
) -> Optional[User]:
    """Find the user who owns a specific subscription.
    
    Args:
        db: Database session
        subscription_id: Subscription ID from notification
        client_state: Client state from notification
        
    Returns:
        User object if found, None otherwise
    """
    users = db.query(User).filter(User.microsoft_subscriptions.isnot(None)).all()
    
    for user in users:
        subscriptions = user.microsoft_subscriptions or {}
        onedrive_subs = subscriptions.get("onedrive", [])
        
        for sub in onedrive_subs:
            if (sub.get("subscription_id") == subscription_id and 
                sub.get("client_state") == client_state):
                return user
    
    return None
