from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.login import authenticate_user
from app.core.token import create_access_token, blacklist_token, get_current_user
from app.schemas.users import Token, UserRead

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/login", response_model=Token, summary="Login and obtain access token")
async def login(email: str = Body(...), password: str = Body(...), db: Session = Depends(get_db)):
    user: UserRead = await authenticate_user(email, password, db)
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    access_token = create_access_token({"sub": user.email})
    return Token(access_token=access_token)

@router.post("/logout", summary="Logout current user (token revocation)")
async def logout(token: str = Body(..., embed=True)):
    blacklist_token(token)
    return {"detail": "Logged out"}

@router.get("/me", response_model=UserRead, summary="Get current user information")
async def get_current_user_info(current_user: UserRead = Depends(get_current_user)):
    return current_user
