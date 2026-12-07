from collections.abc import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.city import schemas
from src.city import models


async def create_city(
        db: AsyncSession,
        city: schemas.CityCreate
) -> models.City:
    db_city = models.City(**city.model_dump())
    db.add(db_city)
    await db.commit()
    await db.refresh(db_city)
    return db_city


async def get_city_by_name(
    db: AsyncSession,
    city_name: str
) -> models.City | None:
    query = (
        select(models.City)
        .where(models.City.name == city_name)
    )
    result = await db.scalars(query)
    return result.first()


async def get_all_cities(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 10,
) -> Sequence[models.City]:
    query = (
        select(models.City)
        .order_by(models.City.id)
        .offset(skip)
        .limit(limit)
    )
    result = await db.scalars(query)
    return result.all()


async def get_city_by_id(
        db: AsyncSession,
        city_id: int,
) -> models.City | None:
    result = await db.get(models.City, city_id)
    return result


async def update_city(
        db: AsyncSession,
        city: schemas.CityUpdate,
        city_id: int,
) -> models.City | None:
    db_city = await get_city_by_id(db=db, city_id=city_id)

    if db_city is None:
        return None

    for field, value in city.model_dump().items():
        setattr(db_city, field, value)

    await db.commit()
    await db.refresh(db_city)
    return db_city


async def delete_city(
    db: AsyncSession,
    city_id: int
) -> models.City | None:
    db_city = await get_city_by_id(db=db, city_id=city_id)

    if db_city is None:
        return None

    await db.delete(db_city)
    await db.commit()
    return db_city


async def get_all_cities_without_pagination(
    db: AsyncSession
) -> Sequence[models.City]:
    query = select(models.City).order_by(models.City.id)
    result = await db.scalars(query)
    return result.all()
