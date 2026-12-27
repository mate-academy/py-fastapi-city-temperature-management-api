from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from temperature import models


async def get_temperatures(
    db: AsyncSession,
    city_id: int | None = None,
) -> Sequence[models.DBTemperature]:
    pass


async def create_temperatures(
    db: AsyncSession,
    temperatures_data: list[tuple[int, float]],
) -> list[models.DBTemperature]:
    pass
