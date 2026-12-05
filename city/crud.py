from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from city import models, schemas
from temperature.weather_client import fetch_all


async def get_city_by_id(db: AsyncSession, city_id: int) -> models.DBCity | None:
    return await db.get(models.DBCity, city_id)


async def get_city_by_name(db: AsyncSession, city_name: str) -> models.DBCity | None:
    return await db.scalar(select(models.DBCity).where(models.DBCity.name == city_name))


async def get_all_cities(db: AsyncSession) -> list[models.DBCity]:
    result = await db.scalars(select(models.DBCity))
    return list(result.all())


async def create_city(db: AsyncSession, city: schemas.CityCreate) -> models.DBCity:
    db_city = models.DBCity(
        name=city.name,
        additional_info=city.additional_info,
    )
    db.add(db_city)
    await db.commit()
    await db.refresh(db_city)
    return db_city


async def update_city(
    db: AsyncSession, city: models.DBCity, city_in: schemas.CityUpdate
) -> models.DBCity:
    city.name = city_in.name
    city.additional_info = city_in.additional_info
    db.add(city)
    await db.commit()
    await db.refresh(city)
    return city


async def delete_city(db: AsyncSession, city: models.DBCity) -> None:
    await db.delete(city)
    await db.commit()
