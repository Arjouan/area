from fastapi import APIRouter, HTTPException, Depends
from app.models import User
from app.crud.users import (
    get_user as crud_get_user,
    create_user as crud_create_user,
    list_users as crud_list_users,
    update_user as crud_update_user,
    delete_user as crud_delete_user
)
from app.schemas.users import UserCreate, UserRead
from sqlalchemy.orm import Session
from app.core.database import get_db
from typing import List
from app.core.token import get_current_user

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/", response_model=List[UserRead], summary="List all users")
async def get_users_list(db: Session = Depends(get_db)):
    return await crud_list_users(db)

@router.post("/", response_model=UserRead, summary="Create a new user")
async def create_new_user(user: UserCreate, db: Session = Depends(get_db)):
    return await crud_create_user(user, db)

@router.get("/{user_id}", response_model=UserRead, summary="Get a user by ID")
async def get_user_by_id(user_id: int, db: Session = Depends(get_db)):
    return await crud_get_user(user_id, db)

@router.put("/{user_id}", response_model=UserRead, summary="Update a user")
async def update_user_by_id(user_id: int, user: UserCreate, db: Session = Depends(get_db)):
    return await crud_update_user(user_id, user, db)

@router.delete("/{user_id}", summary="Delete a user")
async def delete_user_by_id(user_id: int, db: Session = Depends(get_db)):
    return await crud_delete_user(user_id, db)
