from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base
from sqlalchemy.dialects.postgresql import JSONB

class Area(Base):
    __tablename__ = "areas"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    action = Column(String, nullable=False)
    action_config = Column(JSONB, nullable=False)
    reaction = Column(String, nullable=False)
    reaction_config = Column(JSONB, nullable=False)

    owner = relationship("User", back_populates="areas")
