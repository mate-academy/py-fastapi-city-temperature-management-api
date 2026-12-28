from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from city import models, schemas


async def get_all_cities(db: AsyncSession) -> list[models.DBCity]:
    cities = await db.scalars(select(models.DBCity))

    return cities.all()

async def get_city_by_id(db: AsyncSession, city_id: int) -> models.DBCity | None:
    result = await db.scalars(select(models.DBCity).where(models.DBCity.id == city_id))
    return result.first()

async def get_city_by_name(db: AsyncSession, name: str) -> models.DBCity | None:
    result = await db.scalars(select(models.DBCity).where(models.DBCity.name == name))
    return result.first()

async def create_city(
    db: AsyncSession,
    city: schemas.CityCreate
) -> models.DBCity:
    new_city = models.DBCity(
        name=city.name,
        additional_info=city.additional_info,
    )

    db.add(new_city)
    await db.commit()
    await db.refresh(new_city)

    return new_city

async def update_city(
    db: AsyncSession, db_city: models.DBCity, city_in: schemas.CityUpdate
) -> models.DBCity:
    city_data = city_in.model_dump(exclude_unset=True)
    for field_name, new_value in city_data.items():
        if new_value is not None:
            setattr(db_city, field_name, new_value)
    await db.commit()
    await db.refresh(db_city)
    return db_city


async def delete_city(db: AsyncSession, city: models.DBCity) -> None:
    await db.delete(city)
    await db.commit()


