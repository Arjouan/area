from typing import Any, Dict
import httpx
from app.core.config import settings


def build_action_payload(file_data: Dict[str, Any]) -> Dict[str, Any]:
    """Build payload for OneDrive file creation trigger.
    
    Args:
        file_data: Raw file data from Graph API
        
    Returns:
        Formatted payload with file information for reaction templates
    """
    created_by = file_data.get("createdBy", {}).get("user", {})
    creator_name = created_by.get("displayName", "Unknown")
    
    parent_ref = file_data.get("parentReference", {})
    folder_path = parent_ref.get("path", "Unknown location")
    
    # Format file size
    size_bytes = file_data.get("size", 0)
    if size_bytes < 1024:
        size_str = f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        size_str = f"{size_bytes / 1024:.1f} KB"
    else:
        size_str = f"{size_bytes / (1024 * 1024):.1f} MB"
    
    return {
        "file_name": file_data.get("name", "Unknown"),
        "file_id": file_data.get("id", ""),
        "file_size": size_str,
        "file_size_bytes": size_bytes,
        "creator_name": creator_name,
        "created_at": file_data.get("createdDateTime", ""),
        "web_url": file_data.get("webUrl", ""),
        "folder_path": folder_path,
        "parent_id": parent_ref.get("id", ""),
    }

async def create_new_file(db, config: Dict[str, Any], action_payload: Dict[str, Any], current_user):
    """Reaction: create a new file in the specified OneDrive folder.

    config keys expected:
      - file_name (str): required. The name of the file to create.
      - folder_path (str): optional, default 'root'. Folder id or 'root'.
      - message (str): optional, default empty. Can be a template using action_payload.
      - content_type (str): optional, default 'text/plain'.

    The reaction will format `message` using action_payload as template context.
    """
    # validate inputs
    file_name = config.get("file_name")
    if not file_name:
        print("[OneDrive Reaction] Missing required 'file_name' in reaction config")
        return

    folder_path = config.get("folder_path", "root")
    # Support both 'content' (new from frontend) and 'message' (legacy)
    message = config.get("content") or config.get("message", "")
    content_type = config.get("content_type", "text/plain")

    # Apply templating from action_payload
    template_context = action_payload or {}
    try:
        # Allow templating in both message and file_name
        body_text = message.format(**template_context) if message else ""
    except Exception as e:
        print(f"[OneDrive Reaction] Template formatting error for message: {e}, using raw message")
        body_text = message

    try:
        templated_file_name = file_name.format(**template_context)
    except Exception as e:
        print(f"[OneDrive Reaction] Template formatting error for file_name: {e}, using raw file_name")
        templated_file_name = file_name

    # Ensure user token available
    access_token = getattr(current_user, "microsoft_user_token", None)
    if not access_token:
        print(f"[OneDrive Reaction] User {getattr(current_user, 'email', '<unknown>')} has no Microsoft token")
        return

    try:
        created = await upload_file_to_onedrive(
            access_token=access_token,
            folder_path=folder_path,
            file_name=templated_file_name,
            content=body_text.encode("utf-8"),
            content_type=content_type,
        )
        print(f"[OneDrive Reaction] Created file '{templated_file_name}' for user {getattr(current_user, 'email', '')}: {created.get('id')}")
    except Exception as e:
        print(f"[OneDrive Reaction] Failed to create file '{file_name}': {e}")
        return


async def upload_file_to_onedrive(
    access_token: str,
    folder_path: str,
    file_name: str,
    content: bytes,
    content_type: str = "text/plain"
) -> Dict[str, Any]:
    """Upload a small file to OneDrive via Graph PUT /content.

    This was previously in actions.create_file; moved here because it's only used
    by the OneDrive reaction. Keep logic local to the reaction layer.
    """
    GRAPH_BASE_URL = "https://graph.microsoft.com/v1.0"

    # Sanitize filename - remove invalid characters
    import re
    safe_file_name = re.sub(r'[<>:"/\\|?*]', '_', file_name)
    
    if folder_path == "root":
        # For root folder, use the simpler endpoint without the colon path syntax
        url = f"{GRAPH_BASE_URL}/me/drive/root/children/{safe_file_name}/content"
    else:
        # For specific folder, use the item path
        url = f"{GRAPH_BASE_URL}/me/drive/items/{folder_path}/children/{safe_file_name}/content"

    async with httpx.AsyncClient() as client:
        response = await client.put(
            url,
            headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": content_type,
            },
            content=content,
            timeout=20.0,
        )

    if response.status_code not in (200, 201):
        try:
            err = response.json()
        except Exception:
            err = response.text
        print(f"Failed to create file in OneDrive: {response.status_code} - {err}")
        response.raise_for_status()

    return response.json()