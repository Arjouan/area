from fastapi import Request, Depends
from fastapi.responses import RedirectResponse
import json
from urllib.parse import unquote, quote
import httpx
from app.core.config import settings
from sqlalchemy.orm import Session
from app.models.users import User
from app.core.token import get_current_user
from app.core.executors import reaction
from app.schemas.users import UserRead
from urllib.parse import urlparse
from typing import Optional, Tuple

GITHUB_CLIENT_ID = settings.github_client_id
GITHUB_CLIENT_SECRET = settings.github_client_secret
SCOPE = "repo"
BACKEND_BASE_URL = settings.backend_base_url
FRONTEND_BASE_URL = settings.frontend_base_url
REDIRECT_URI = f"{BACKEND_BASE_URL}/github/callback"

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


async def auth_github(request: Request, current_user: UserRead):
    origin = request.headers.get("origin") or request.headers.get("Origin")
    sanitized_origin = _sanitize_origin(origin)
    state_value = _serialize_state(current_user.email, sanitized_origin)

    github_auth_url = (
        f"https://github.com/login/oauth/authorize"
        f"?client_id={GITHUB_CLIENT_ID}"
        f"&redirect_uri={REDIRECT_URI}"
        f"&scope={SCOPE}"
        f"&state={state_value}"
    )
    return RedirectResponse(url=github_auth_url)


async def get_auth_url(request: Request, current_user: UserRead):
    origin = request.headers.get("origin") or request.headers.get("Origin")
    sanitized_origin = _sanitize_origin(origin)
    state_value = _serialize_state(current_user.email, sanitized_origin)

    github_auth_url = (
        f"https://github.com/login/oauth/authorize"
        f"?client_id={GITHUB_CLIENT_ID}"
        f"&redirect_uri={REDIRECT_URI}"
        f"&scope={SCOPE}"
        f"&state={state_value}"
    )
    return {
        "auth_url": github_auth_url,
        "message": "Visit this URL in your browser to authorize GitHub"
    }


async def callback(request: Request, code: str, state: str, db: Session):
    redirect_base = FRONTEND_BASE_URL
    user_email = None
    email_from_state, origin_from_state = _parse_state(state)
    if email_from_state:
        user_email = email_from_state
    if origin_from_state:
        sanitized = _sanitize_origin(origin_from_state)
        if sanitized:
            redirect_base = sanitized

    try:
        async with httpx.AsyncClient() as client:
            r = await client.post(
                "https://github.com/login/oauth/access_token",
                headers={"Accept": "application/json"},
                data={
                    "client_id": GITHUB_CLIENT_ID,
                    "client_secret": GITHUB_CLIENT_SECRET,
                    "code": code,
                    "redirect_uri": REDIRECT_URI,
                    "state": state,
                },
                timeout=10.0
            )
            reply = r.json()
    except Exception as e:
        print(f"Error exchanging code for token: {e}")
        return RedirectResponse(url=f"{redirect_base}/dashboard/services?github_auth=error")
    
    access_token = reply.get("access_token")
    
    if access_token:
        github_token = access_token
        row = None
        if user_email:
            row = db.query(User).filter(User.email == user_email).first()

        if not row:
            print(f"No user found for state/email='{user_email}', token will not be saved.")
        else:
            row.github_user_token = github_token
            db.commit()
            db.refresh(row)

        return RedirectResponse(url=f"{redirect_base}/dashboard/services?github_auth=success")
    else:
        return RedirectResponse(url=f"{redirect_base}/dashboard/services?github_auth=error")


async def create_webhook(db: Session, current_user: UserRead, action_config : dict):
    user = db.query(User).filter(User.email == current_user.email).first()
    
    if not user:
        return {"status": "error", "error": "User not found"}
    
    if not user.github_user_token:
        return {"status": "error", "error": "GitHub not connected. Please connect your GitHub account first."}
    
    if not settings.server_external_address:
        return {"status": "error", "error": "external URL not configured. Please add SERVER_EXTERNAL_ADDRESS to .env file."}
    
    github_token = user.github_user_token
    print(action_config)
    repo_owner = action_config["repo_owner"]
    repo_name = action_config["repo_name"]
    repo_url = f"https://api.github.com/repos/{repo_owner}/{repo_name}"
    
    headers = {
        "Authorization": f"token {github_token}",
        "Accept": "application/vnd.github+json"
    }
    body = {
        "name": "web",
        "active": True,
        "events": ["push"],
        "config": {
            "url": f"{settings.server_external_address}/hooks/github",
            "content_type": "json",
            "insecure_ssl": "0"
        }
    }
    
    try:
        async with httpx.AsyncClient() as client:
            r = await client.post(
                f"{repo_url}/hooks",
                headers=headers,
                json=body,
                timeout=10.0
            )
            response_data = r.json()
            print("GitHub webhook response:", response_data)
            
            if r.status_code == 201:
                return {
                    "status": "success", 
                    "message": f"Webhook created successfully for {repo_owner}/{repo_name}", 
                    "data": response_data
                }
            else:
                return {
                    "status": "error", 
                    "message": response_data.get("message", "Failed to create webhook"), 
                    "data": response_data
                }
    except httpx.TimeoutException:
        return {"status": "error", "error": "Request to GitHub timed out"}
    except Exception as e:
        return {"status": "error", "error": f"Failed to create webhook: {str(e)}"}


async def github_hook_action(request: Request, db: Session):
    body = await request.body()
    body_str = body.decode("utf-8")
    body_str = unquote(body_str)

    try:
        data = json.loads(body_str)
        print("GitHub webhook data:", data)
        
        repo_owner = data["repository"]["owner"]["login"]
        repo_name = data["repository"]["name"]

        print(f"[DEBUG] Calling reaction with action='github_new_push', config={{'repo_owner': '{repo_owner}', 'repo_name': '{repo_name}'}}")
        await reaction(db, "github_new_push", {"repo_owner": repo_owner, "repo_name": repo_name})
        print("[DEBUG] Reaction call completed")
        
        return {"status": "ok", "message": "Webhook processed successfully"}
    except json.JSONDecodeError:
        return {"status": "error", "error": "Invalid JSON", "body": body_str}
    except KeyError as e:
        return {"status": "error", "error": f"Missing required field: {str(e)}"}
    except Exception as e:
        return {"status": "error", "error": f"Failed to process webhook: {str(e)}"}


async def create_issue(db: Session, current_user: UserRead, repo_owner: str, repo_name: str, title: str, body: str):
    user = db.query(User).filter(User.email == current_user.email).first()
    
    if not user:
        return {"status": "error", "error": "User not found"}
    
    if not user.github_user_token:
        return {"status": "error", "error": "GitHub not connected. Please connect your GitHub account first."}
    
    github_token = user.github_user_token
    repo_url = f"https://api.github.com/repos/{repo_owner}/{repo_name}"
    
    headers = {
        "Authorization": f"token {github_token}",
        "Accept": "application/vnd.github+json"
    }
    data = {
        "title": title,
        "body": body
    }
    
    try:
        async with httpx.AsyncClient() as client:
            r = await client.post(
                f"{repo_url}/issues",
                headers=headers,
                json=data,
                timeout=10.0
            )
            response_data = r.json()
            print("GitHub issue response:", response_data)
            
            if r.status_code == 201:
                return {
                    "status": "success",
                    "message": "Issue created successfully",
                    "data": response_data
                }
            else:
                return {
                    "status": "error",
                    "message": response_data.get("message", "Failed to create issue"),
                    "data": response_data
                }
    except httpx.TimeoutException:
        return {"status": "error", "error": "Request to GitHub timed out"}
    except Exception as e:
        return {"status": "error", "error": f"Failed to create issue: {str(e)}"}
