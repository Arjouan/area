from fastapi import APIRouter, Request, Depends
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.token import get_current_user
from app.schemas.users import UserRead
from app.services.microsoft.onedrive import actions as onedrive_actions
from app.services.microsoft.onedrive import reactions as onedrive_reactions
from app.services.microsoft.onedrive import subscription as onedrive_subscription
from app.schemas.onedrive import OneDriveSubscriptionCreate
from app.models.users import User
from app.models.settings import AppSettings
from app.core.executors import reaction
from app.core.config import settings

router = APIRouter(prefix="/microsoft/onedrive", tags=["onedrive"])


@router.post("/create-file")
async def test_create_onedrive_file(
    payload: dict,
    current_user: UserRead = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Test endpoint to trigger the OneDrive create-file reaction directly.

    Body (JSON):
      - reaction_config: dict (keys: file_name, folder_path, message, content_type)
      - action_payload: dict (optional) - used for templating
    """
    reaction_config = payload.get("reaction_config") or payload.get("config")
    action_payload = payload.get("action_payload", {})

    if not reaction_config:
        return {"status": "error", "message": "Missing reaction_config in body"}

    user = db.query(User).filter(User.email == current_user.email).first()
    if not user or not user.microsoft_user_token:
        return {"status": "error", "message": "Connect Microsoft account first."}

    # Call the reaction handler directly
    try:
        await onedrive_reactions.create_new_file(db, reaction_config, action_payload, user)
        return {"status": "triggered"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


@router.post("/subscribe")
async def subscribe_onedrive_folder(
    payload: OneDriveSubscriptionCreate,
    current_user: UserRead = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Subscribe to OneDrive folder changes (new files)."""
    user = db.query(User).filter(User.email == current_user.email).first()
    if not user or not user.microsoft_user_token:
        return {"status": "error", "message": "Connect Microsoft account first."}

    external_server_address = settings.server_external_address
    
    notification_url = f"{external_server_address}/microsoft/onedrive/webhook"

    try:
        folder_path = payload.folder_path or "root"
        subscription = await onedrive_subscription.create_user_subscription(
            db=db,
            user=user,
            notification_url=notification_url,
            folder_path=folder_path
        )
        return {"status": "created", "subscription": subscription}
    except ValueError as e:
        return {"status": "error", "message": str(e)}

@router.get("/subscriptions")
async def list_onedrive_subscriptions(
    current_user: UserRead = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all OneDrive subscriptions for the current user."""
    user = db.query(User).filter(User.email == current_user.email).first()
    if not user:
        return {"subscriptions": []}

    subscriptions = onedrive_subscription.list_user_subscriptions(user)
    return {"subscriptions": subscriptions}


@router.delete("/subscriptions/{subscription_id}")
async def delete_onedrive_subscription(
    subscription_id: str,
    current_user: UserRead = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a OneDrive subscription."""
    user = db.query(User).filter(User.email == current_user.email).first()
    if not user or not user.microsoft_user_token:
        return {"status": "error", "message": "No subscription found."}

    try:
        await onedrive_subscription.delete_user_subscription(
            db=db,
            user=user,
            subscription_id=subscription_id
        )
        return {"status": "deleted", "subscription_id": subscription_id}
    except ValueError as e:
        return {"status": "error", "message": str(e)}


@router.get("/files")
async def list_onedrive_files(
    folder_path: str = "root",
    current_user: UserRead = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List files in a OneDrive folder. Use to find folder IDs."""
    user = db.query(User).filter(User.email == current_user.email).first()
    if not user or not user.microsoft_user_token:
        return {"error": "Connect Microsoft account first."}

    access_token = user.microsoft_user_token
    files = await onedrive_actions.list_files_in_folder(access_token, folder_path)
    return {"folder": folder_path, "items": files}


@router.post("/webhook")
async def onedrive_webhook(request: Request, db: Session = Depends(get_db)):
    """Handle OneDrive webhook notifications for file changes."""
    # Handle Microsoft Graph validation
    validation_token = request.query_params.get("validationToken")
    if validation_token:
        return PlainTextResponse(content=validation_token, status_code=200)

    payload = await request.json()
    notifications = payload.get("value", [])
    if not notifications:
        return {"status": "ignored"}

    print(f"[OneDrive Webhook] Received {len(notifications)} notification(s)")

    for note in notifications:
        subscription_id = note.get("subscriptionId")
        client_state = note.get("clientState")
        resource = note.get("resource")
        resource_data = note.get("resourceData", {})
        
        print(f"[OneDrive Webhook] Processing notification: subscription={subscription_id}, resource={resource}")
        
        # Find the user who owns this subscription
        matched_user = onedrive_subscription.find_subscription_owner(
            db=db,
            subscription_id=subscription_id,
            client_state=client_state
        )
        
        if not matched_user:
            print(f"[OneDrive Webhook] No user found for subscription {subscription_id}")
            continue
        
        print(f"[OneDrive Webhook] Matched subscription to user {matched_user.email}")
        
        # Get the folder_path from the subscription metadata
        user_subscriptions = matched_user.microsoft_subscriptions or {}
        onedrive_subs = user_subscriptions.get("onedrive", [])
        folder_path = "root"  # Default
        for sub in onedrive_subs:
            if sub.get("subscription_id") == subscription_id:
                folder_path = sub.get("folder_path", "root")
                break
        
        access_token = matched_user.microsoft_user_token
        if not access_token:
            print(f"[OneDrive Webhook] User {matched_user.email} has no access token")
            continue
        
        # OneDrive root notifications don't include the item ID
        # We need to query for recent changes instead
        item_id = resource_data.get("id")
        
        if not item_id:
            print(f"[OneDrive Webhook] No item ID in notification, querying recent changes...")
            
            try:
                # Get the most recent file(s) - likely the one just uploaded
                recent_items = await onedrive_actions.get_recent_changes(access_token, resource)
                
                if not recent_items:
                    print(f"[OneDrive Webhook] No recent items found")
                    continue
                
                # Process the most recent item (first in the list)
                file_data = recent_items[0]
                print(f"[OneDrive Webhook] Most recent file: {file_data.get('name', 'Unknown')}")
                
                # Skip folders, only process files
                if "folder" in file_data:
                    print(f"[OneDrive Webhook] Skipping folder: {file_data.get('name')}")
                    continue
                
                action_payload = onedrive_reactions.build_action_payload(file_data)
                print(f"[OneDrive Webhook] Action payload: {action_payload}")
                # print(f"[OneDrive Webhook] Triggering reaction for user {matched_user.id}")

                # Include both subscription_id AND folder_path to match AREA config
                await reaction(db, "onedrive_new_file", {"subscription_id": subscription_id, "folder_path": folder_path}, action_payload)

            except Exception as exc:
                print(f"[OneDrive Webhook] Error processing recent changes: {exc}")
                continue
            
            continue  # Skip to next notification

        # If we have an item ID, use it directly (for specific folder subscriptions)
        print(f"[OneDrive Webhook] Extracted item_id: {item_id}")

        try:
            file_data = await onedrive_actions.get_file_details(access_token, item_id)
            print(f"[OneDrive Webhook] File details: {file_data.get('name', 'Unknown')}")
            
            action_payload = onedrive_reactions.build_action_payload(file_data)
            print(f"[OneDrive Webhook] Action payload: {action_payload}")
            # print(f"[OneDrive Webhook] Triggering reaction for user {matched_user.id}")

            # Include both subscription_id AND folder_path to match AREA config
            await reaction(db, "onedrive_new_file", {"subscription_id": subscription_id, "folder_path": folder_path}, action_payload)

        except Exception as exc:
            print(f"[OneDrive Webhook] Failed to fetch OneDrive file '{item_id}': {exc}")
            continue

    return {"status": "processed", "notifications": len(notifications)}
