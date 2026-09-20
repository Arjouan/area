
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.users import User
from app.schemas.users import UserCreate, UserRead

async def list_users(db: Session):
    rows = db.execute(select(User)).scalars().all()
    return [UserRead(id=r.id, username=r.username, email=r.email, is_active=r.is_active, is_admin=r.is_admin, github_user_token=r.github_user_token, microsoft_user_token=r.microsoft_user_token, steam_id=r.steam_id) for r in rows]

async def get_user(user_id: int, db: Session):
    row = db.get(User, user_id)
    if row is None:
        raise HTTPException(status_code=404, detail="User not found")
    return UserRead(id=row.id, username=row.username, email=row.email, is_active=row.is_active, is_admin=row.is_admin, github_user_token=row.github_user_token, microsoft_user_token=row.microsoft_user_token, steam_id=row.steam_id)

async def create_user(user: UserCreate, db: Session):
    existing_user = db.execute(select(User).where(User.email == user.email)).scalar_one_or_none()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    existing_username = db.execute(select(User).where(User.username == user.username)).scalar_one_or_none()
    if existing_username:
        raise HTTPException(status_code=400, detail="Username already taken")

    import hashlib
    hashed_password = hashlib.sha256(user.password.encode()).hexdigest()
    
    row = User(
        username=user.username, 
        email=user.email, 
        hashed_password=hashed_password,
        is_active=user.is_active
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return UserRead(id=row.id, username=row.username, email=row.email, is_active=row.is_active, is_admin=row.is_admin, github_user_token=row.github_user_token, microsoft_user_token=row.microsoft_user_token, steam_id=row.steam_id)

async def delete_user(user_id: int, db: Session):
    row = db.get(User, user_id)
    if row is None:
        raise HTTPException(status_code=404, detail="User not found")
    db.delete(row)
    db.commit()
    return {"detail": "User deleted"}

async def update_user(user_id: int, user: UserCreate, db: Session):
    row = db.get(User, user_id)
    if row is None:
        raise HTTPException(status_code=404, detail="User not found")
    row.username = user.username
    row.email = user.email
    row.is_active = user.is_active
    if user.password:
        import hashlib
        row.hashed_password = hashlib.sha256(user.password.encode()).hexdigest()
    db.commit()
    db.refresh(row)
    return UserRead(id=row.id, username=row.username, email=row.email, is_active=row.is_active, is_admin=row.is_admin, github_user_token=row.github_user_token, microsoft_user_token=row.microsoft_user_token, steam_id=row.steam_id)
