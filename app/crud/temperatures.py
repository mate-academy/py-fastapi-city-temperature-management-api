from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import City, Temperature


async def get_temperatures(
    db: AsyncSession,
    city_id: int | None = None,
) -> list[Temperature]:
    statement = select(Temperature).order_by(Temperature.date_time.desc(), Temperature.id.desc())
    if city_id is not None:
        statement = statement.where(Temperature.city_id == city_id)
    result = await db.execute(statement)
    return list(result.scalars().all())


async def create_temperature(
    db: AsyncSession,
    city_id: int,
    temperature: float,
) -> Temperature:
    record = Temperature(
        city_id=city_id,
        date_time=datetime.now(timezone.utc),
        temperature=temperature,
    )
    db.add(record)
    await db.flush()
    return record
