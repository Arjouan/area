from fastapi import APIRouter, Request, Depends
from app.services.github import actions
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.users import UserRead
from app.core.token import get_current_user
from app.schemas.github import GithubWebhookCreate

router = APIRouter(prefix="/github", tags=["github"])

@router.get("/auth")
async def github_auth(
    request: Request,
    current_user: UserRead = Depends(get_current_user)
):
    return await actions.auth_github(request, current_user)

@router.get("/auth-url")
async def github_auth_url(
    request: Request,
    current_user: UserRead = Depends(get_current_user)
):
    """Get GitHub OAuth URL as JSON (for curl/API use)"""
    return await actions.get_auth_url(request, current_user)

@router.get("/callback")
async def github_callback(request: Request, code: str, state: str, db: Session = Depends(get_db)):
    return await actions.callback(request, code, state, db)

@router.get("/status")
async def github_status(
    current_user: UserRead = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get GitHub authentication status for the current user"""
    from app.models.users import User
    import httpx

    user = db.query(User).filter(User.email == current_user.email).first()
    if not user:
        return {"authenticated": False, "username": None}
    
    if not user.github_user_token:
        return {"authenticated": False, "username": None}
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://api.github.com/user",
                headers={
                    "Authorization": f"token {user.github_user_token}",
                    "Accept": "application/vnd.github+json"
                },
                timeout=5.0
            )
            
            if response.status_code == 200:
                user_data = response.json()
                return {"authenticated": True, "username": user_data.get("login", user.username)}
            else:
                return {"authenticated": False, "username": None}
    except Exception as e:
        print(f"GitHub token validation error: {e}")
        return {"authenticated": False, "username": None}

@router.post("/disconnect")
async def github_disconnect(
    current_user: UserRead = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Disconnect GitHub by removing the stored token"""
    from app.models.users import User

    user = db.query(User).filter(User.email == current_user.email).first()
    if not user:
        return {"success": False, "message": "User not found"}

    user.github_user_token = None
    db.commit()
    db.refresh(user)
    
    return {"success": True, "message": "GitHub disconnected successfully"}

@router.post("/create-webhook")
async def create_github_webhook(
    request: Request,
    current_user: UserRead = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a GitHub webhook"""
    data : dict = await request.json()
    repo_owner = data.get('repo_owner')
    repo_name = data.get('repo_name')
    
    if not repo_owner or not repo_name:
        return {"status": "error", "error": "repo_owner and repo_name are required"}
    
    action_config = {
        "repo_owner": repo_owner,
        "repo_name": repo_name
    }
    
    return await actions.create_webhook(db, current_user, action_config)

@router.post("/issue")
async def create_github_issue(
    request: Request,
    current_user: UserRead = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a GitHub issue"""
    data = await request.json()
    return await actions.create_issue(
        db, 
        current_user, 
        data.get('repo_owner'),
        data.get('repo_name'),
        data.get('title'),
        data.get('body')
    )
