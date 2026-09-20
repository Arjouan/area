from datetime import datetime, timedelta
from jose import jwt, JWTError
from fastapi import HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.core.database import get_db
from app.schemas.users import UserRead
from app.models.users import User
import os

SECRET_KEY = os.getenv("APP_SECRET_KEY", "change-me-dev")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# In-memory blacklist (ephemeral; replace with DB for persistence)
TOKEN_BLACKLIST: set[str] = set()

def blacklist_token(token: str):
    TOKEN_BLACKLIST.add(token)

def is_blacklisted(token: str) -> bool:
    return token in TOKEN_BLACKLIST

# Create a signed JWT access token
def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# Dependency to retrieve current authenticated user
async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> UserRead:
    if is_blacklisted(token):
        raise HTTPException(status_code=401, detail="Token revoked")
    cred_exc = HTTPException(status_code=401, detail="Could not validate credentials")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str | None = payload.get("sub")
        if email is None:
            raise cred_exc
    except JWTError:
        raise cred_exc
    user = db.execute(select(User).where(User.email == email)).scalar_one_or_none()
    if user is None:
        raise cred_exc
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