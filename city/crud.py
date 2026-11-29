from typing import Sequence

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from city import models, schemas
from temperature.models import DBTemperature


async def get_cities(db: AsyncSession) -> Sequence[models.DBCity]:
    result = await db.scalars(select(models.DBCity).order_by(models.DBCity.id))
    return result.all()


async def get_city(db: AsyncSession, city_id: int) -> models.DBCity | None:
    return await db.get(models.DBCity, city_id)


async def get_city_by_name(
    db: AsyncSession, name: str
) -> models.DBCity | None:
    return await db.scalar(
        select(models.DBCity).where(models.DBCity.name == name)
    )


async def create_city(
    db: AsyncSession, city: schemas.CityCreate
) -> models.DBCity:
    db_city = models.DBCity(**city.model_dump())
    db.add(db_city)
    await db.commit()
    await db.refresh(db_city)
    return db_city


async def update_city(
    db: AsyncSession, db_city: models.DBCity, city: schemas.CityUpdate
) -> models.DBCity:
    for field, value in city.model_dump().items():
        setattr(db_city, field, value)
    await db.commit()
    await db.refresh(db_city)
    return db_city


async def delete_city(db: AsyncSession, db_city: models.DBCity) -> None:
    await db.execute(
        delete(DBTemperature).where(DBTemperature.city_id == db_city.id)
    )
    await db.delete(db_city)
    await db.commit()
