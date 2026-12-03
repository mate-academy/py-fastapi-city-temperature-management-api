from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import delete, select

from app import models, schemas
from app.database import DBSession

router = APIRouter(prefix="/cities", tags=["cities"])


async def get_city_or_404(city_id: int, db: DBSession) -> models.City:
    """Dependency: load the city named in the path, or respond with 404."""
    city = await db.get(models.City, city_id)
    if city is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"City with id {city_id} not found",
        )
    return city


CityOr404 = Annotated[models.City, Depends(get_city_or_404)]


@router.get("", response_model=list[schemas.City])
async def list_cities(db: DBSession):
    result = await db.execute(select(models.City).order_by(models.City.id))
    return result.scalars().all()


@router.post("", response_model=schemas.City, status_code=status.HTTP_201_CREATED)
async def create_city(city_in: schemas.CityCreate, db: DBSession):
    city = models.City(**city_in.model_dump())
    db.add(city)
    await db.commit()
    await db.refresh(city)
    return city


@router.get("/{city_id}", response_model=schemas.City)
async def get_city(city: CityOr404):
    return city


@router.put("/{city_id}", response_model=schemas.City)
async def update_city(city_in: schemas.CityCreate, city: CityOr404, db: DBSession):
    """Replace the city's name and additional_info with the values in the body."""
    city.name = city_in.name
    city.additional_info = city_in.additional_info
    await db.commit()
    await db.refresh(city)
    return city


@router.delete("/{city_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_city(city: CityOr404, db: DBSession):
    # Temperature rows reference the city, so remove them first.
    await db.execute(delete(models.Temperature).where(models.Temperature.city_id == city.id))
    await db.delete(city)
    await db.commit()
