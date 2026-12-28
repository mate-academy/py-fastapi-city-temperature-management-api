from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from city import models, crud, schemas
from dependencies import get_db

router = APIRouter()


DBDep = Annotated[AsyncSession, Depends(get_db)]


@router.get("/cities", response_model=list[schemas.City])
async def get_cities(db: DBDep):
    return await crud.get_all_cities(db)

@router.post("/cities", response_model=schemas.City)
async def create_city(
    city: schemas.CityCreate,
    db: Annotated[AsyncSession, Depends(get_db)]
):
    existing_city = await crud.get_city_by_name(db, city.name)
    if existing_city:
        raise HTTPException(status_code=400, detail="City already exists")

    return await crud.create_city(db, city)

@router.get("/cities/{city_id}", response_model=schemas.City)
async def get_city(city_id: int, db: DBDep):
    db_city = await crud.get_city_by_id(db, city_id)
    if not db_city:
        raise HTTPException(status_code=404, detail="City not found")

    return db_city

@router.put("/cities/{city_id}", response_model=schemas.City)
async def update_city(city_id: int, city: schemas.CityUpdate, db: DBDep):
    db_city = await crud.get_city_by_id(db, city_id)
    if not db_city:
        raise HTTPException(status_code=404, detail="City not found")

    return await crud.update_city(db, db_city, city)


@router.delete("/cities/{city_id}", status_code=204)
async def delete_city(city_id: int, db: DBDep):
    db_city = await crud.get_city_by_id(db, city_id)
    if not db_city:
        raise HTTPException(status_code=404, detail="City not found")

    await crud.delete_city(db, db_city)
