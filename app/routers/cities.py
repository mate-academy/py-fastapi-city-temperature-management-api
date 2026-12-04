from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.cities import (
    create_city,
    delete_city,
    get_cities,
    get_city,
    get_city_by_name,
    update_city,
)
from app.database import get_db
from app.schemas import CityCreate, CityResponse, CityUpdate

router = APIRouter(prefix="/cities", tags=["cities"])


@router.post("", response_model=CityResponse, status_code=status.HTTP_201_CREATED)
async def create(city_data: CityCreate, db: AsyncSession = Depends(get_db)):
    existing = await get_city_by_name(db, city_data.name)
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="City already exists")
    return await create_city(db, city_data)


@router.get("", response_model=list[CityResponse])
async def list_cities(db: AsyncSession = Depends(get_db)):
    return await get_cities(db)


@router.get("/{city_id}", response_model=CityResponse)
async def retrieve_city(city_id: int, db: AsyncSession = Depends(get_db)):
    city = await get_city(db, city_id)
    if city is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="City not found")
    return city


@router.put("/{city_id}", response_model=CityResponse)
async def replace_city(
    city_id: int,
    city_data: CityUpdate,
    db: AsyncSession = Depends(get_db),
):
    city = await get_city(db, city_id)
    if city is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="City not found")
    if city_data.name is not None:
        existing = await get_city_by_name(db, city_data.name)
        if existing and existing.id != city_id:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="City already exists")
    return await update_city(db, city, city_data)


@router.delete("/{city_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_city(city_id: int, db: AsyncSession = Depends(get_db)):
    city = await get_city(db, city_id)
    if city is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="City not found")
    await delete_city(db, city)
