from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from city import models


async def get_all_temperatures(
    db: AsyncSession,
    city_id: int | None = None,
) -> list[models.DBTemperature]:
    stmt = select(models.DBTemperature)

    if city_id is not None:
        stmt = stmt.where(models.DBTemperature.city_id == city_id)

    result = await db.scalars(stmt)
    return list(result.all())
