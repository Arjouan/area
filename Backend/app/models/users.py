from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB
from app.core.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    github_user_token = Column(String, nullable=True)
    microsoft_user_token = Column(String, nullable=True)
    microsoft_subscriptions = Column(JSONB, nullable=True)
    steam_id = Column(String, nullable=True)
    steam_user_data = Column(JSONB, nullable=True)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)

    # relationships
    areas = relationship("Area", back_populates="owner")
