from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from city import crud as city_crud, models
from dependencies import WeatherFetcher


async def update_all_temperatures(
    db: AsyncSession, fetcher: WeatherFetcher
) -> tuple[list[models.DBTemperature], dict[str, str]]:
    cities = await city_crud.get_all_cities(db)
    results = await fetcher([city.name for city in cities])
    now = datetime.now(timezone.utc)

    updated: list[models.DBTemperature] = []
    failed: dict[str, str] = {}

    for city, result in zip(cities, results):
        if isinstance(result, Exception):
            failed[city.name] = str(result)
        else:
            updated.append(
                models.DBTemperature(city_id=city.id, date_time=now, temperature=result)
            )

    db.add_all(updated)
    await db.commit()
    return updated, failed
