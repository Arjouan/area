from fastapi import Request
from fastapi.responses import RedirectResponse
import json
from urllib.parse import unquote, quote, urlparse
from typing import Optional, Tuple
import httpx
from app.core.config import settings
from sqlalchemy.orm import Session
from app.schemas.users import UserRead
from app.models.users import User

BACKEND_BASE_URL = settings.backend_base_url
FRONTEND_BASE_URL = settings.frontend_base_url


def _serialize_state(email: str, origin: Optional[str]) -> str:
    payload = {"email": email}
    if origin:
        payload["origin"] = origin
    return quote(json.dumps(payload))


def _parse_state(state: Optional[str]) -> Tuple[Optional[str], Optional[str]]:
    if not state:
        return (None, None)
    decoded = unquote(state)
    try:
        data = json.loads(decoded)
        email = data.get("email")
        origin = data.get("origin")
        return email, origin
    except (json.JSONDecodeError, TypeError):
        return (decoded or None, None)


def _sanitize_origin(origin: Optional[str]) -> Optional[str]:
    if not origin:
        return None
    parsed = urlparse(origin)
    if parsed.scheme in ("http", "https") and parsed.netloc:
        return f"{parsed.scheme}://{parsed.netloc}"
    return None


def _build_return_to(state_value: str) -> str:
    return f"{BACKEND_BASE_URL}/steam/callback?state={state_value}"


def _build_auth_url(return_to_url: str) -> str:
    return (
        f"https://steamcommunity.com/openid/login"
        f"?openid.ns=http://specs.openid.net/auth/2.0"
        f"&openid.mode=checkid_setup"
        f"&openid.return_to={quote(return_to_url, safe='')}"
        f"&openid.realm={BACKEND_BASE_URL}/"
        f"&openid.identity=http://specs.openid.net/auth/2.0/identifier_select"
        f"&openid.claimed_id=http://specs.openid.net/auth/2.0/identifier_select"
    )


async def build_auth_url(request: Request, current_user: UserRead):
    origin = request.headers.get("origin") or request.headers.get("Origin")
    sanitized_origin = _sanitize_origin(origin)
    state_value = _serialize_state(current_user.email, sanitized_origin)
    return_to_url = _build_return_to(state_value)
    steam_auth_url = _build_auth_url(return_to_url)
    return {
        "auth_url": steam_auth_url,
        "message": "Navigate to this URL to authenticate with Steam"
    }


async def auth_steam(request: Request, current_user: UserRead):
    origin = request.headers.get("origin") or request.headers.get("Origin")
    sanitized_origin = _sanitize_origin(origin)
    state_value = _serialize_state(current_user.email, sanitized_origin)
    return_to_url = _build_return_to(state_value)
    steam_auth_url = _build_auth_url(return_to_url)
    return RedirectResponse(url=steam_auth_url)

async def callback(request : Request, db: Session):
    params = dict(request.query_params)
    
    print(f"[Steam Callback] Received params: {params}")

    state_param = params.get("state", "")
    email_from_state, origin_from_state = _parse_state(state_param)
    user_email = email_from_state
    redirect_base = FRONTEND_BASE_URL
    if origin_from_state:
        sanitized_origin = _sanitize_origin(origin_from_state)
        if sanitized_origin:
            redirect_base = sanitized_origin

    try:
        verify_data = {}
        for key, value in params.items():
            if key != 'state':
                verify_data[key] = value

        verify_data['openid.mode'] = 'check_authentication'
        
        print(f"[Steam Callback] Verifying with data: {verify_data}")
        
        async with httpx.AsyncClient() as client:
            verify_response = await client.post(
                "https://steamcommunity.com/openid/login", 
                data=verify_data,
                timeout=10.0
            )
            
            print(f"[Steam Callback] Verification response: {verify_response.text}")
            
            if "is_valid:true" not in verify_response.text:
                print("[Steam Callback] Steam OAuth verification failed")
                return RedirectResponse(url=f"{redirect_base}/dashboard/services?steam_auth=error")
    except Exception as e:
        print(f"[Steam Callback] Error during verification: {e}")
        return RedirectResponse(url=f"{redirect_base}/dashboard/services?steam_auth=error")

    claimed_id = params.get("openid.claimed_id", "")
    steam_id = claimed_id.split("/")[-1] if claimed_id else None
    
    print(f"[Steam Callback] Extracted Steam ID: {steam_id}")

    if not steam_id:
        print("[Steam Callback] No Steam ID found in claimed_id")
        return RedirectResponse(url=f"{FRONTEND_BASE_URL}/dashboard/services?steam_auth=error")

    print(f"[Steam Callback] State parameter: {state_param}, Email: {user_email}, Origin: {origin_from_state}")

    if not user_email:
        print("[Steam Callback] No user email found in state parameter")
        return RedirectResponse(url=f"{redirect_base}/dashboard/services?steam_auth=error")
    
    user = db.query(User).filter(User.email == user_email).first()
    if not user:
        print(f"[Steam Callback] No user found with email: {user_email}")
        return RedirectResponse(url=f"{redirect_base}/dashboard/services?steam_auth=error")
    
    print(f"[Steam Callback] Updating user {user.email} with Steam ID: {steam_id}")
    user.steam_id = steam_id
    db.commit()
    db.refresh(user)
    
    print("[Steam Callback] Successfully saved Steam ID")
    await refresh_steam_user_data(db, user)
    return RedirectResponse(url=f"{redirect_base}/dashboard/services?steam_auth=success")

async def refresh_steam_user_data(db: Session, current_user: UserRead) -> dict:
    """Refresh the stored Steam user profile data using the API key.
    
    Returns:
        dict with status and updated profile data
    """
    user = db.query(User).filter(User.email == current_user.email).first()
    if not user:
        return {"status": "error", "message": "User not found"}
    
    if not user.steam_id:
        return {"status": "error", "message": "Steam account not connected"}

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://api.steampowered.com/ISteamUser/GetPlayerSummaries/v2/",
                params={
                    "key": settings.steam_api_key,
                    "steamids": user.steam_id
                },
                timeout=10.0
            )
            
            if response.status_code != 200:
                return {"status": "error", "message": f"Steam API error: {response.status_code}"}
            
            profile_data = response.json()
            players = profile_data.get("response", {}).get("players", [])
            
            if not players:
                return {"status": "error", "message": "Could not fetch Steam profile"}
            
            player = players[0]
            steam_user_data = {
                "personaname": player.get("personaname"),
                "profileurl": player.get("profileurl"),
                "avatar": player.get("avatar"),
                "avatarmedium": player.get("avatarmedium"),
                "avatarfull": player.get("avatarfull"),
                "profilestate": player.get("profilestate"),
                "personastate": player.get("personastate"),
                "lastlogoff": player.get("lastlogoff"),
                "timecreated": player.get("timecreated"),
                "loccountrycode": player.get("loccountrycode"),
            }

            user.steam_user_data = steam_user_data
            db.commit()
            db.refresh(user)
            
            return {
                "status": "success",
                "message": "Steam profile data refreshed",
                "profile": steam_user_data
            }
            
    except Exception as e:
        return {"status": "error", "message": f"Error refreshing profile data: {str(e)}"}

async def get_status(db: Session, current_user: UserRead) -> dict:
    """Get the Steam connection status for the current user.
    
    Returns:
        dict with connection status and profile data
    """
    user = db.query(User).filter(User.email == current_user.email).first()
    if not user:
        return {"authenticated": False, "has_api_key": False}
    
    return {
        "authenticated": user.steam_id is not None,
        "steam_id": user.steam_id,
        "profile": user.steam_user_data
    }


async def disconnect(db: Session, current_user: UserRead) -> dict:
    """Disconnect Steam account by removing stored data.
    
    Returns:
        dict with success status
    """
    user = db.query(User).filter(User.email == current_user.email).first()
    if not user:
        return {"status": "error", "message": "User not found"}
    
    user.steam_id = None
    user.steam_user_data = None
    db.commit()
    db.refresh(user)
    
    return {"status": "success", "message": "Steam account disconnected"}


async def get_user_games(db: Session, current_user: UserRead) -> dict:
    """Fetch the list of games owned by the current user.
    
    Returns:
        dict with game_count and games list
    """
    user = db.query(User).filter(User.email == current_user.email).first()
    if not user or not user.steam_id:
        return {"error": "Steam not connected"}
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://api.steampowered.com/IPlayerService/GetOwnedGames/v1/",
                params={
                    "key": settings.steam_api_key,
                    "steamid": user.steam_id,
                    "include_appinfo": True,
                    "include_played_free_games": True
                },
                timeout=10.0
            )
            
            if response.status_code == 200:
                return response.json().get("response", {})
            else:
                return {"error": f"Steam API returned status {response.status_code}"}
    except Exception as e:
        return {"error": str(e)}
