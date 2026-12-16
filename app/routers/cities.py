from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app import models, schemas, dependencies

router = APIRouter(prefix="/cities", tags=["Cities"])


@router.post(
    "/",
    response_model=schemas.CityResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_city(
        city: schemas.CityCreate,
        db: AsyncSession = Depends(dependencies.get_db)
):
    # Checking if such a city exists
    result = await db.execute(select(models.City).where(models.City.name == city.name))
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="City already exists")

    db_city = models.City(**city.model_dump())
    db.add(db_city)
    await db.commit()
    await db.refresh(db_city)
    return db_city


@router.get("/", response_model=List[schemas.CityResponse])
async def get_cities(db: AsyncSession = Depends(dependencies.get_db)):
    result = await db.execute(select(models.City))
    return result.scalars().all()


@router.get("/{city_id}", response_model=schemas.CityResponse)
async def get_city(city_id: int, db: AsyncSession = Depends(dependencies.get_db)):
    result = await db.execute(select(models.City).where(models.City.id == city_id))
    city = result.scalars().first()
    if not city:
        raise HTTPException(status_code=404, detail="City not found")
    return city


@router.put("/{city_id}", response_model=schemas.CityResponse)
async def update_city(
        city_id: int,
        city_update: schemas.CityUpdate,
        db: AsyncSession = Depends(dependencies.get_db)
):
    result = await db.execute(select(models.City).where(models.City.id == city_id))
    city = result.scalars().first()
    if not city:
        raise HTTPException(status_code=404, detail="City not found")

    # We update only the fields that have been provided.
    update_data = city_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(city, key, value)

    await db.commit()
    await db.refresh(city)
    return city


@router.delete("/{city_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_city(city_id: int, db: AsyncSession = Depends(dependencies.get_db)):
    result = await db.execute(select(models.City).where(models.City.id == city_id))
    city = result.scalars().first()
    if not city:
        raise HTTPException(status_code=404, detail="City not found")

    await db.delete(city)
    await db.commit()
