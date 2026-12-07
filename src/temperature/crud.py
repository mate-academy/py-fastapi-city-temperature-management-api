from collections.abc import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.temperature import models


async def get_temperatures(
    db: AsyncSession,
    city_id: int | None = None,
) -> Sequence[models.Temperature]:
    query = select(models.Temperature).order_by(models.Temperature.date_time)

    if city_id is not None:
        query = query.where(models.Temperature.city_id == city_id)
    result = await db.scalars(query)
    return result.all()


async def create_temperatures(
    db: AsyncSession,
    temperatures: list[models.Temperature]
):
    db.add_all(temperatures)
    await db.commit()
