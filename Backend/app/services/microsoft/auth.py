from fastapi import Request
from fastapi.responses import RedirectResponse
import json
from urllib.parse import unquote, quote, urlparse
from typing import Optional, Tuple
import httpx
from app.core.config import settings
from sqlalchemy.orm import Session
from app.schemas.users import UserMicrosoftToken, UserRead
from app.models.users import User

MICROSOFT_CLIENT_ID = settings.microsoft_client_id
MICROSOFT_CLIENT_SECRET = settings.microsoft_client_secret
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


def _build_auth_url(state_value: str) -> str:
    redirect_uri = f"{BACKEND_BASE_URL}/microsoft/callback"
    return (
        f"https://login.microsoftonline.com/common/oauth2/v2.0/authorize"
        f"?client_id={MICROSOFT_CLIENT_ID}"
        f"&response_type=code"
        f"&redirect_uri={redirect_uri}"
        f"&response_mode=query"
        f"&scope=User.Read%20Mail.Read%20Mail.ReadWrite%20Mail.Send%20Files.Read%20Files.ReadWrite"
        f"&state={state_value}"
        f"&prompt=consent"
    )


async def build_auth_url(request: Request, current_user: UserRead):
    origin = request.headers.get("origin") or request.headers.get("Origin")
    sanitized_origin = _sanitize_origin(origin)
    state_value = _serialize_state(current_user.email, sanitized_origin)
    microsoft_auth_url = _build_auth_url(state_value)
    return {
        "auth_url": microsoft_auth_url,
        "message": "Navigate to this URL to authenticate with Microsoft"
    }


async def auth_microsoft(request: Request, current_user: UserRead):
    origin = request.headers.get("origin") or request.headers.get("Origin")
    sanitized_origin = _sanitize_origin(origin)
    state_value = _serialize_state(current_user.email, sanitized_origin)
    microsoft_auth_url = _build_auth_url(state_value)
    return RedirectResponse(url=microsoft_auth_url)

async def callback(request : Request, code :str, state : str, db: Session):
    redirect_base = FRONTEND_BASE_URL
    user_email = None
    email_from_state, origin_from_state = _parse_state(state)
    if email_from_state:
        user_email = email_from_state
    if origin_from_state:
        sanitized = _sanitize_origin(origin_from_state)
        if sanitized:
            redirect_base = sanitized

    async with httpx.AsyncClient() as client:
        token_data = {
            "client_id": MICROSOFT_CLIENT_ID,
            "code": code,
            "redirect_uri": f"{BACKEND_BASE_URL}/microsoft/callback",
            "grant_type": "authorization_code",
        }
        r = await client.post(
            "https://login.microsoftonline.com/common/oauth2/v2.0/token",
            data=token_data,
        )
        reply = r.json()
        if "error" in reply:
            print(f"Microsoft OAuth error: {reply.get('error_description', reply.get('error'))}")
            return RedirectResponse(url=f"{redirect_base}/dashboard/services?microsoft_auth=error")
    
    access_token = reply.get("access_token")

    if access_token:
        microsoft_token = access_token
        row = None
        if user_email:
            row = db.query(User).filter(User.email == user_email).first()

        if not row:
            print(f"No user found for state/email='{user_email}', token will not be saved.")
        else:
            row.microsoft_user_token = microsoft_token
            db.commit()
            db.refresh(row)

        return RedirectResponse(url=f"{redirect_base}/dashboard/services?microsoft_auth=success")
    else:
        return RedirectResponse(url=f"{redirect_base}/dashboard/services?microsoft_auth=error")
