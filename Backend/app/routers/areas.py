from app.crud import areas as crud_areas
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.schemas.areas import AreaRead, AreaBase
from app.core.database import get_db
from typing import List
from app.schemas.users import UserRead
from app.core.token import get_current_user

router = APIRouter(
    prefix="/areas",
    tags=["area"],
)

@router.post("/", status_code=201)
async def create_item(area: AreaBase, db: Session = Depends(get_db), current_user: UserRead = Depends(get_current_user)):
    return await crud_areas.create_area(area, db, current_user)

@router.get("/", response_model=List[AreaRead])
async def list_items(db: Session = Depends(get_db), current_user: UserRead = Depends(get_current_user)):
    return await crud_areas.get_areas(db, current_user)

@router.get("/{area_id}", response_model=AreaRead)
async def get_area(area_id: int, db: Session = Depends(get_db), current_user: UserRead = Depends(get_current_user)):
    return await crud_areas.get_area(area_id, db)

@router.delete("/{area_id}", status_code=204)
async def delete_area(area_id: int, db: Session = Depends(get_db), current_user: UserRead = Depends(get_current_user)):
    await crud_areas.delete_area(area_id, db, current_user)
    return None

@router.put("/{area_id}", response_model=AreaRead)
async def update_area(area_id: int, area: AreaBase, db: Session = Depends(get_db), current_user: UserRead = Depends(get_current_user)):
    return await crud_areas.update_area(area_id, area, db, current_user)
