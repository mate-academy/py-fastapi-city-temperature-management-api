import asyncio

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.cities import get_cities
from app.crud.temperatures import create_temperature, get_temperatures
from app.database import get_db
from app.models import City
from app.schemas import TemperatureResponse
from app.services.weather import WeatherReading, WeatherService

router = APIRouter(prefix="/temperatures", tags=["temperatures"])


@router.post("/update", response_model=list[TemperatureResponse])
async def update_temperatures(db: AsyncSession = Depends(get_db)):
    cities = await get_cities(db)
    if not cities:
        return []

    weather_service = WeatherService()
    tasks = [
        weather_service.fetch_temperature(city.id, city.name)
        for city in cities
    ]
    readings = await asyncio.gather(*tasks, return_exceptions=True)

    records = []
    failures = []
    for city, reading in zip(cities, readings):
        if isinstance(reading, BaseException):
            failures.append(f"{city.name}: {reading}")
            continue
        if not isinstance(reading, WeatherReading):
            failures.append(f"{city.name}: Unexpected weather result: {reading!r}")
            continue
        record = await create_temperature(db, reading.city_id, reading.temperature)
        records.append(record)

    await db.commit()
    for record in records:
        await db.refresh(record)

    if not records and failures:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail={"message": "Unable to fetch weather for all cities", "errors": failures},
        )
    return records


@router.get("", response_model=list[TemperatureResponse])
async def list_temperatures(
    city_id: int | None = None,
    db: AsyncSession = Depends(get_db),
):
    if city_id is not None:
        city = await db.get(City, city_id)
        if city is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="City not found")
    return await get_temperatures(db, city_id)
