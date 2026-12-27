from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from temperature import models


async def get_temperatures(
    db: AsyncSession,
    city_id: int | None = None,
) -> Sequence[models.DBTemperature]:
    stmt = select(models.DBTemperature)

    if city_id is not None:
        stmt = stmt.where(models.DBTemperature.city_id == city_id)

    stmt = stmt.order_by(
        models.DBTemperature.date_time.desc(),
        models.DBTemperature.id.desc(),
    )

    temperatures = await db.scalars(stmt)
    return temperatures.all()


async def create_temperatures(
    db: AsyncSession,
    temperatures_data: list[tuple[int, float]],
) -> list[models.DBTemperature]:
    new_temperatures = [
        models.DBTemperature(city_id=city_id, temperature=temperature)
        for city_id, temperature in temperatures_data
    ]

    db.add_all(new_temperatures)
    await db.commit()

    return new_temperatures
