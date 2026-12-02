import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from city.models import City
from temperature.models import Temperature
from temperature.weather_service import get_weather


async def get_all_temperatures(db: AsyncSession):
    result = await db.scalars(
        select(Temperature)
        .options(selectinload(Temperature.city))
    )
    return result.all()


async def get_all_temperatures_for_specific_city(
        db: AsyncSession,
        city_id: int
):

    db_city_id = await db.scalar(select(City).where(City.id == city_id))
    if not db_city_id:
        return None
    result = await db.scalars(
        select(Temperature)
        .options(selectinload(Temperature.city))
        .where(Temperature.city_id == city_id)
    )
    return result.all()

async def post_temperatures(db: AsyncSession):
    cities = await db.scalars(select(City))
    temperatures = []

    for city in cities:
        city_temperature = await get_weather(city.name)
        temperature = Temperature(
            city_id=city.id,
            temperature=city_temperature,
            date_time=datetime.datetime.now(),
        )
        db.add(temperature)
        temperatures.append(temperature)
    await db.commit()
    result = await db.scalars(
        select(Temperature)
        .options(selectinload(Temperature.city))
        .where(Temperature.id.in_([t.id for t in temperatures]))
    )

    return result.all()

