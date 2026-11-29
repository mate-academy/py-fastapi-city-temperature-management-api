import asyncio
from datetime import datetime, timezone
from typing import Sequence

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from city.models import DBCity
from temperature import models, schemas
from temperature.service import WeatherServiceError, fetch_current_temperature


async def get_temperatures(
    db: AsyncSession,
    city_id: int | None = None,
    skip: int = 0,
    limit: int = 100,
) -> Sequence[models.DBTemperature]:
    stmt = select(models.DBTemperature)
    if city_id is not None:
        stmt = stmt.where(models.DBTemperature.city_id == city_id)
    stmt = stmt.order_by(models.DBTemperature.id).offset(skip).limit(limit)
    result = await db.scalars(stmt)
    return result.all()


async def update_temperatures(
    db: AsyncSession, client: httpx.AsyncClient
) -> schemas.TemperatureUpdateResult:
    cities = (await db.scalars(select(DBCity).order_by(DBCity.id))).all()

    results = await asyncio.gather(
        *(fetch_current_temperature(client, city.name) for city in cities),
        return_exceptions=True,
    )

    recorded_at = datetime.now(timezone.utc).replace(tzinfo=None)
    created: list[models.DBTemperature] = []
    failed: list[schemas.FailedCityUpdate] = []

    for city, result in zip(cities, results):
        if isinstance(result, WeatherServiceError):
            failed.append(
                schemas.FailedCityUpdate(
                    city_id=city.id, city_name=city.name, detail=str(result)
                )
            )
            continue
        if isinstance(result, BaseException):
            raise result
        created.append(
            models.DBTemperature(
                city_id=city.id, date_time=recorded_at, temperature=result
            )
        )

    db.add_all(created)
    await db.commit()

    return schemas.TemperatureUpdateResult(
        updated=[
            schemas.Temperature.model_validate(item) for item in created
        ],
        failed=failed,
    )
