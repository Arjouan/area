from pydantic import BaseModel, EmailStr
from typing import List, Optional

class UserBase(BaseModel):
    email: EmailStr
    username: str

class UserCreate(UserBase):
    password: str
    is_active: bool = True

class UserRead(UserBase):
    id: int
    is_active: bool
    is_admin: bool
    github_user_token : str | None = None
    microsoft_user_token : str | None = None
    steam_id : str | None = None
    # class Config:
    #     from_attributes = True
# class UserGithubToken(UserRead):
#     github_user_token : str

class UserMicrosoftToken(UserBase):
    microsoft_user_token : str

    class Config:
        from_attributes = True  # pydantic v2 replacement for orm_mode

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"