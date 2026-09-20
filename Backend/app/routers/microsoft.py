from fastapi import APIRouter, Request, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.token import get_current_user
from app.schemas.users import UserRead
from app.services.microsoft import auth
from app.models.users import User

router = APIRouter(prefix="/microsoft", tags=["microsoft"])

@router.get("/auth-url")
async def microsoft_auth_url(
    request: Request,
    current_user: UserRead = Depends(get_current_user)
):
    """Get Microsoft OAuth authentication URL for the current authenticated user"""
    return await auth.build_auth_url(request, current_user)

@router.get("/auth")
async def microsoft_auth(
    request: Request,
    current_user: UserRead = Depends(get_current_user)
):
    """Initiate Microsoft OAuth authentication for the current authenticated user"""
    return await auth.auth_microsoft(request, current_user)

@router.get("/callback")
async def microsoft_callback(request: Request, code: str, state: str, db: Session = Depends(get_db)):
    return await auth.callback(request, code, state, db)

@router.get("/status")
async def microsoft_status(current_user: UserRead = Depends(get_current_user), db: Session = Depends(get_db)):
    from app.models.users import User
    import httpx

    user = db.query(User).filter(User.email == current_user.email).first()
    if not user or not user.microsoft_user_token:
        return {"authenticated": False, "user": None}
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://graph.microsoft.com/v1.0/me",
                headers={
                    "Authorization": f"Bearer {user.microsoft_user_token}",
                    "Accept": "application/json"
                },
                timeout=5.0
            )
            
            if response.status_code == 200:
                user_data = response.json()
                return {"authenticated": True, "user": user_data.get("userPrincipalName", user.username)}
            else:
                return {"authenticated": False, "user": None}
    except Exception as e:
        print(f"Microsoft token validation error: {e}")
        return {"authenticated": False, "user": None}

@router.post("/disconnect")
async def microsoft_disconnect(current_user: UserRead = Depends(get_current_user), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == current_user.email).first()
    if not user:
        return {"success": False, "message": "User not found"}
    user.microsoft_user_token = None
    db.commit()
    db.refresh(user)
    
    return {"success": True, "message": "Microsoft account disconnected successfully"}
