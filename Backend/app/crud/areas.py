
from fastapi import HTTPException, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.areas import Area
from app.schemas.areas import AreaCreate
from app.schemas.users import UserRead
from app.models.users import User
from typing import Any
from app.services.github.actions import create_webhook
from app.core.executors import teams_message, send_mail
from app.services.microsoft.onedrive import subscription as onedrive_subscription
from app.services.microsoft.outlook import subscription as outlook_subscription
from app.core.config import settings
from app.services.tomorrowio.actions import create_tomorrow_webhook


async def create_teams_message_hook(db: Session, config: dict, action_config: dict, current_user: User):

    if not config.get("webhook_url"):
        raise HTTPException(status_code=400, detail="Teams reaction requires a webhook_url")
    if not config.get("message"):
        raise HTTPException(status_code=400, detail="Teams reaction requires a message")

async def create_send_email_hook(db: Session, config: dict, action_config: dict, current_user: User):

    if current_user.microsoft_user_token is None:
        raise HTTPException(status_code=400, detail="User does not have a Microsoft token")
    if not config.get("to_recipients"):
        raise HTTPException(status_code=400, detail="Email reaction requires a to_recipients")
    if not config.get("subject"):
        raise HTTPException(status_code=400, detail="Email reaction requires a subject")
    if not config.get("body"):
        raise HTTPException(status_code=400, detail="Email reaction requires a body")

async def create_onedrive_file_hook(db: Session, config: dict, action_config: dict, current_user: User):

    if current_user.microsoft_user_token is None:
        raise HTTPException(status_code=400, detail="User does not have a Microsoft token")
    if not config.get("file_name"):
        raise HTTPException(status_code=400, detail="OneDrive file reaction requires a file_name")

async def create_area(area: AreaCreate, db: Session, current_user: UserRead):
    owner = db.query(User).filter(User.id == current_user.id).first()
    if not owner:
        raise HTTPException(status_code=404, detail="User not found")

    area_data = area.model_dump()

    # Handle automatic subscription creation for OneDrive and Outlook
    if area.action in ["onedrive_new_file", "email_received", "email_sent"]:
        # Check if user has Microsoft token
        if not owner.microsoft_user_token:
            raise HTTPException(
                status_code=400, 
                detail=f"Microsoft account must be connected to use {area.action} action"
            )
        
        # Check for existing subscription with same config
        existing_subs = owner.microsoft_subscriptions or {}
        subscription_id = None
        
        if area.action == "onedrive_new_file":
            folder_path = area.action_config.get("folder_path", "root")
            external_server_address = settings.server_external_address
            notification_url = f"{external_server_address}/microsoft/onedrive/webhook"
            subscription = await onedrive_subscription.create_user_subscription(
                db=db,
                user=owner,
                notification_url=notification_url,
                folder_path=folder_path
            )
            subscription_id = subscription.get("id")
            print(f"Created new OneDrive subscription: {subscription_id}")
        
        elif area.action in ["email_received", "email_sent"]:
            # Determine mailbox folder
            if area.action == "email_sent":
                mailbox_folder = "sentitems"
            else:
                mailbox_folder = area.action_config.get("mailbox_folder", "inbox")
            
            # Check if subscription already exists for this folder
            for sub in existing_subs.get("outlook", []):
                if sub.get("mailbox_folder") == mailbox_folder:
                    subscription_id = sub.get("subscription_id")
                    print(f"Reusing existing Outlook subscription: {subscription_id}")
                    break
            
            # Create new subscription if not found
            if not subscription_id:
                external_server_address = settings.server_external_address
                notification_url = f"{external_server_address}/microsoft/outlook/webhook"
                subscription = await outlook_subscription.create_user_subscription(
                    db=db,
                    user=owner,
                    notification_url=notification_url,
                    mailbox_folder=mailbox_folder
                )
                subscription_id = subscription.get("id")
                print(f"Created new Outlook subscription: {subscription_id}")

        if subscription_id:
            area_data["action_config"] = {**area.action_config, "subscription_id": subscription_id}

    action_handler = {
        "push": create_webhook,
        "is_raining": create_tomorrow_webhook
    }
    handler = action_handler.get(area.action)
    if handler:
        await handler(db, current_user, area.action_config)

    reaction_handlers = {
        # "github_open_issue": None,
        "teams_new_message": create_teams_message_hook,
        "send_outlook_email": create_send_email_hook,
        "create_onedrive_file": create_onedrive_file_hook
    }
    handler = reaction_handlers.get(area.reaction)

    if handler:
        await handler(db, area.reaction_config, area.action_config, current_user)

    row = Area(
        **area_data,
        owner=owner
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


async def get_areas(db: Session, current_user: UserRead):
    areas = db.query(Area).filter(Area.user_id == current_user.id).all()
    return areas


async def get_area(area_id: int, db: Session):
    area = db.query(Area).filter(Area.id == area_id).first()
    if not area:
        raise HTTPException(status_code=404, detail="Area not found")
    return area


async def delete_area(area_id: int, db: Session, current_user: UserRead):
    area = db.query(Area).filter(Area.id == area_id).first()
    if not area:
        raise HTTPException(status_code=404, detail="Area not found")

    if area.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this area")

    if area.action in ["onedrive_new_file", "email_received", "email_sent"]:
        subscription_id = area.action_config.get("subscription_id")
        if subscription_id:
            user = db.query(User).filter(User.id == area.user_id).first()
            if user:
                areas_using_sub = db.query(Area).filter(
                    Area.user_id == user.id,
                    Area.action == area.action
                ).all()
                
                count = sum(1 for a in areas_using_sub if a.action_config.get("subscription_id") == subscription_id)

                if count <= 1:
                    print(f"Deleting subscription {subscription_id} (last area using it)")
                    try:
                        if area.action == "onedrive_new_file":
                            await onedrive_subscription.delete_user_subscription(
                                db=db,
                                user=user,
                                subscription_id=subscription_id
                            )
                        elif area.action in ["email_received", "email_sent"]:
                            await outlook_subscription.delete_user_subscription(
                                db=db,
                                user=user,
                                subscription_id=subscription_id
                            )
                    except Exception as e:
                        print(f"Failed to delete subscription {subscription_id}: {e}")
                else:
                    print(f"Keeping subscription {subscription_id} (still used by {count-1} other area(s))")
    
    db.delete(area)
    db.commit()
    return None


async def update_area(area_id: int, area_update: AreaCreate, db: Session, current_user: UserRead):
    area = db.query(Area).filter(Area.id == area_id).first()
    if not area:
        raise HTTPException(status_code=404, detail="Area not found")
    
    # Check if user owns this area
    if area.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this area")
    
    # Update fields
    update_data = area_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(area, field, value)
    
    db.commit()
    db.refresh(area)
    return area
