from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.users import User
from app.schemas.users import UserRead

async def authenticate_user(email: str, password: str, db: Session):
    user = db.execute(select(User).where(User.email == email)).scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    import hashlib
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    if user.hashed_password != hashed_password:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return UserRead(
        id=user.id,
        username=user.username,
        email=user.email,
        is_active=user.is_active,
        is_admin=user.is_admin,
        github_user_token=user.github_user_token,
        microsoft_user_token=user.microsoft_user_token,
        steam_id=user.steam_id
    )

async def logout_user():
    return {"detail": "User logged out"}
