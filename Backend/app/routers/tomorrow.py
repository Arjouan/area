from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.tomorrowio.actions import create_tomorrow_webhook
from app.schemas.tomorrow import TomorrowRaining
router = APIRouter(prefix="/tomorrow", tags=["tomorrow"])


@router.post("/")
async def get_users_list(city : TomorrowRaining, db: Session = Depends(get_db)):
    return await create_tomorrow_webhook(city.city)