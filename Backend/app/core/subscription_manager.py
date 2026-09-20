"""
Subscription manager for automatic OneDrive and Outlook subscription management.
Handles creation, deletion, and reuse of subscriptions when AREAs are created/deleted.
"""

from typing import Dict, Any, Optional, List
from sqlalchemy.orm import Session
from app.models.users import User
from app.models.areas import Area
from app.services.microsoft.onedrive import subscription as onedrive_subscription
from app.services.microsoft.outlook import subscription as outlook_subscription
from app.core.config import settings


async def find_existing_subscription(
    user: User,
    service: str,
    action: str,
    action_config: Dict[str, Any]
) -> Optional[str]:
    """
    Find an existing subscription for the same service/action/config.
    
    Args:
        user: User object
        service: Service name ('onedrive' or 'outlook')
        action: Action name (e.g., 'onedrive_new_file', 'email_received')
        action_config: Action configuration
        
    Returns:
        subscription_id if found, None otherwise
    """
    subscriptions = user.microsoft_subscriptions or {}
    service_subs = subscriptions.get(service, [])
    
    for sub in service_subs:
        # For OneDrive, match by folder_path
        if service == "onedrive":
            folder_path = action_config.get("folder_path", "root")
            if sub.get("folder_path") == folder_path:
                return sub.get("subscription_id")
        elif service == "outlook":
            mailbox_folder = action_config.get("mailbox_folder", "inbox")
            if sub.get("mailbox_folder") == mailbox_folder:
                return sub.get("subscription_id")
    
    return None


async def create_subscription_for_action(
    db: Session,
    user: User,
    action: str,
    action_config: Dict[str, Any]
) -> Optional[str]:
    """
    Create or reuse a subscription for an action.
    
    Args:
        db: Database session
        user: User object
        action: Action name
        action_config: Action configuration
        
    Returns:
        subscription_id if created/found, None if not applicable
    """
    if action == "onedrive_new_file":
        existing_sub_id = await find_existing_subscription(user, "onedrive", action, action_config)
        if existing_sub_id:
            print(f"[SubscriptionManager] Reusing existing OneDrive subscription: {existing_sub_id}")
            return existing_sub_id
        external_server_address = settings.server_external_address
        notification_url = f"{external_server_address}/microsoft/onedrive/webhook"
        folder_path = action_config.get("folder_path", "root")
        
        print(f"[SubscriptionManager] Creating new OneDrive subscription for folder: {folder_path}")
        subscription = await onedrive_subscription.create_user_subscription(
            db=db,
            user=user,
            notification_url=notification_url,
            folder_path=folder_path
        )
        return subscription.get("id")
    
    elif action in ["email_received", "email_sent"]:
        if action == "email_sent":
            mailbox_folder = "sentitems"
        else:
            mailbox_folder = action_config.get("mailbox_folder", "inbox")

        config_to_check = {"mailbox_folder": mailbox_folder}
        existing_sub_id = await find_existing_subscription(user, "outlook", action, config_to_check)
        if existing_sub_id:
            print(f"[SubscriptionManager] Reusing existing Outlook subscription: {existing_sub_id}")
            return existing_sub_id

        external_server_address = settings.server_external_address
        notification_url = f"{external_server_address}/microsoft/outlook/webhook"
        
        print(f"[SubscriptionManager] Creating new Outlook subscription for folder: {mailbox_folder}")
        subscription = await outlook_subscription.create_user_subscription(
            db=db,
            user=user,
            notification_url=notification_url,
            mailbox_folder=mailbox_folder
        )
        return subscription.get("id")
    return None


async def delete_subscription_if_unused(
    db: Session,
    user: User,
    action: str,
    subscription_id: str
) -> bool:
    """
    Delete a subscription if no other AREAs are using it.
    
    Args:
        db: Database session
        user: User object
        action: Action name
        subscription_id: Subscription ID to potentially delete
        
    Returns:
        True if subscription was deleted, False if still in use
    """
    areas_using_sub = db.query(Area).filter(
        Area.user_id == user.id,
        Area.action == action
    ).all()

    count = 0
    for area in areas_using_sub:
        if area.action_config.get("subscription_id") == subscription_id:
            count += 1

    if count == 0:
        print(f"[SubscriptionManager] No areas using subscription {subscription_id}, deleting...")
        
        if action == "onedrive_new_file":
            await onedrive_subscription.delete_user_subscription(
                db=db,
                user=user,
                subscription_id=subscription_id
            )
        elif action in ["email_received", "email_sent"]:
            await outlook_subscription.delete_user_subscription(
                db=db,
                user=user,
                subscription_id=subscription_id
            )
        
        print(f"[SubscriptionManager] Subscription {subscription_id} deleted")
        return True
    else:
        print(f"[SubscriptionManager] Subscription {subscription_id} still used by {count} area(s), keeping it")
        return False


async def cleanup_area_subscriptions(
    db: Session,
    area: Area
) -> None:
    """
    Clean up subscriptions when an area is deleted.
    
    Args:
        db: Database session
        area: Area object being deleted
    """
    user = db.query(User).filter(User.id == area.user_id).first()
    if not user:
        return

    subscription_id = area.action_config.get("subscription_id")
    if not subscription_id:
        return
    
    action = area.action
    await delete_subscription_if_unused(db, user, action, subscription_id)
