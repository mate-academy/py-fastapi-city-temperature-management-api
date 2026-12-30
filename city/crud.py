from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from city import models
from city import schemas


async def get_all_cities(db: AsyncSession) -> Sequence[models.DBCity]:
    cities = await db.scalars(select(models.DBCity))

    return cities.all()


async def get_city_by_id(
    db: AsyncSession,
    city_id: int,
) -> models.DBCity | None:
    return await db.get(models.DBCity, city_id)


async def create_city(
    db: AsyncSession,
    city_in: schemas.CityCreate,
) -> models.DBCity:
    db_city = models.DBCity(
        name=city_in.name,
        additional_info=city_in.additional_info,
    )
    db.add(db_city)
    await db.commit()
    await db.refresh(db_city)
    return db_city


async def update_city(
    db: AsyncSession,
    city_id: int,
    city_in: schemas.CityCreate,
) -> models.DBCity | None:
    db_city = await db.get(models.DBCity, city_id)

    if db_city is None:
        return None

    db_city.name = city_in.name
    db_city.additional_info = city_in.additional_info

    await db.commit()

    return db_city


async def delete_city(db: AsyncSession, city_id: int) -> bool:
    db_city = await db.get(models.DBCity, city_id)

    if db_city is None:
        return False

    await db.delete(db_city)
    await db.commit()
    return True
