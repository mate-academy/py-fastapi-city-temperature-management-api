from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from dependencies import get_db
from city import schemas, crud

router = APIRouter(prefix="/cities", tags=["cities"])

DBSession = Annotated[AsyncSession, Depends(get_db)]


@router.post("", response_model=schemas.City)
async def create_city(city: schemas.CityCreate, db: DBSession):
    if await crud.get_city_by_name(db, city.name):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="City with this name already exists",
        )
    return await crud.create_city(db, city)


@router.get("", response_model=list[schemas.City])
async def read_cities(db: DBSession):
    return await crud.get_all_cities(db=db)


@router.get("/{city_id}/", response_model=schemas.City)
async def read_city(city_id: int, db: DBSession):
    db_city = await crud.get_city_by_id(db=db, city_id=city_id)

    if not db_city:
        raise HTTPException(status_code=404, detail="City not found")

    return db_city


@router.put("/{city_id}/", response_model=schemas.City)
async def update_city(city_id: int, city_in: schemas.CityUpdate, db: DBSession):
    db_city = await crud.get_city_by_id(db=db, city_id=city_id)
    if not db_city:
        raise HTTPException(status_code=404, detail="City not found")

    existing = await crud.get_city_by_name(db=db, city_name=city_in.name)
    if existing and existing.id != city_id:
        raise HTTPException(
            status_code=400, detail="City with this name already exists"
        )

    return await crud.update_city(db, db_city, city_in)


@router.delete("/{city_id}/", status_code=status.HTTP_204_NO_CONTENT)
async def delete_city(city_id: int, db: DBSession):
    db_city = await crud.get_city_by_id(db=db, city_id=city_id)
    if not db_city:
        raise HTTPException(status_code=404, detail="City not found")

    await crud.delete_city(db, db_city)
