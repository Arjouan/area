import secrets
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List

import httpx

GRAPH_BASE_URL = "https://graph.microsoft.com/v1.0"


def build_subscription_payload(notification_url: str, folder_path: str = "root") -> Dict[str, Any]:
    """Build subscription payload for OneDrive folder monitoring.
    
    Args:
        notification_url: Public HTTPS URL for webhook notifications
        folder_path: Path to monitor - "root" for root folder, or specific folder ID/path
    """
    # Subscriptions expire after 3 days for drive root, 1 hour for specific folders
    expiration = datetime.now(timezone.utc) + timedelta(hours=1)
    
    # Resource format for OneDrive:
    # - "me/drive/root" for root folder changes
    # If folder_path is "root", use "me/drive/root", otherwise assume it's an item ID
    if folder_path == "root":
        resource = "me/drive/root"
    else:
        # Assume it's a specific item ID
        resource = f"me/drive/items/{folder_path}"
    
    return {
        "changeType": "updated",  # OneDrive uses "updated" for file changes/additions
        "notificationUrl": notification_url,
        "resource": resource,
        "expirationDateTime": expiration.isoformat(),
        "clientState": secrets.token_urlsafe(16),
    }


async def create_subscription(
    access_token: str,
    notification_url: str,
    folder_path: str = "root"
) -> Dict[str, Any]:
    """Create a Graph API subscription for OneDrive folder changes."""
    payload = build_subscription_payload(notification_url, folder_path=folder_path)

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
    
    # Better error handling
    if response.status_code != 201:
        error_detail = response.text
        try:
            error_json = response.json()
            error_detail = error_json.get("error", {}).get("message", response.text)
        except Exception:
            pass
        print(f"OneDrive subscription failed: {response.status_code} - {error_detail}")
        response.raise_for_status()
    
    data = response.json()
    data["clientState"] = payload["clientState"]  # Graph doesn't echo it back
    return data


async def delete_subscription(access_token: str, subscription_id: str) -> None:
    """Delete a OneDrive subscription."""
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


async def get_file_details(access_token: str, item_id: str) -> Dict[str, Any]:
    """Get details about a specific file/folder in OneDrive.
    
    Args:
        access_token: Microsoft Graph access token
        item_id: The ID of the OneDrive item
    """
    select_fields = "id,name,size,createdDateTime,createdBy,webUrl,parentReference"
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{GRAPH_BASE_URL}/me/drive/items/{item_id}?$select={select_fields}",
            headers={
                "Authorization": f"Bearer {access_token}",
                "Accept": "application/json",
            },
            timeout=10.0,
        )
    response.raise_for_status()
    return response.json()


async def list_files_in_folder(
    access_token: str,
    folder_path: str = "root"
) -> List[Dict[str, Any]]:
    """List all files in a OneDrive folder.
    
    Args:
        access_token: Microsoft Graph access token
        folder_path: "root" for root folder, or folder ID
    """
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{GRAPH_BASE_URL}/me/drive/{folder_path}/children",
            headers={
                "Authorization": f"Bearer {access_token}",
                "Accept": "application/json",
            },
            timeout=10.0,
        )
    response.raise_for_status()
    data = response.json()
    return data.get("value", [])


async def get_recent_changes(access_token: str, resource: str = "me/drive/root") -> List[Dict[str, Any]]:
    """Get recent changes in a OneDrive folder.
    
    Since webhook notifications don't include the changed item ID, we need to
    query for recent changes to find what was added/modified.
    
    Args:
        access_token: Microsoft Graph access token
        resource: The resource path (e.g., "me/drive/root")
    
    Returns:
        List of recently changed items
    """
    # For root folder, get the recent children
    # Use lastModifiedDateTime which is more reliable than createdDateTime
    try:
        async with httpx.AsyncClient() as client:
            # Try with ordering first
            response = await client.get(
                f"{GRAPH_BASE_URL}/{resource}/children?$orderby=lastModifiedDateTime desc&$top=5",
                headers={
                    "Authorization": f"Bearer {access_token}",
                    "Accept": "application/json",
                },
                timeout=10.0,
            )
            
            # If ordering fails (400), try without it
            if response.status_code == 400:
                print("[OneDrive] Ordering not supported, fetching without orderby")
                response = await client.get(
                    f"{GRAPH_BASE_URL}/{resource}/children?$top=10",
                    headers={
                        "Authorization": f"Bearer {access_token}",
                        "Accept": "application/json",
                    },
                    timeout=10.0,
                )
            
        response.raise_for_status()
        data = response.json()
        items = data.get("value", [])
        
        # If we couldn't order on the server side, sort client-side
        if items:
            # Sort by lastModifiedDateTime, most recent first
            items.sort(key=lambda x: x.get("lastModifiedDateTime", ""), reverse=True)
        
        return items
    except Exception as exc:
        print(f"Failed to get recent changes: {exc}")
        return []
