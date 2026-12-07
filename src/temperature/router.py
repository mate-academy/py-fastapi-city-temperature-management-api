import asyncio
import httpx
from fastapi import APIRouter, HTTPException, Query, status
from datetime import datetime

from src.dependencies import DBSession
from src.city import crud as city_crud
from src.temperature import crud, models
from src.temperature import schemas
from src.temperature.weather import fetch_temperature

router = APIRouter(prefix="/temperatures", tags=["temperatures"])


@router.post("/update")
async def update_temperatures(db: DBSession):
    cities = await city_crud.get_all_cities_without_pagination(db)

    async with httpx.AsyncClient(timeout=10) as client:
        results = await asyncio.gather(
            *[fetch_temperature(client, city.name) for city in cities]
        )

    now = datetime.now()
    temperatures = []
    failed = []

    for city, temp in zip(cities, results):
        if temp is None:
            failed.append(city.name)
        else:
            temperatures.append(
                models.Temperature(
                    city_id=city.id,
                    date_time=now,
                    temperature=temp,
                )
            )

    await crud.create_temperatures(
        db=db,
        temperatures=temperatures
    )

    return {
        "updated": len(temperatures),
        "failed": failed
    }


@router.get("", response_model=list[schemas.Temperature])
async def read_temperature(db: DBSession, city_id: int | None = Query(None)):
    if city_id is not None:
        db_city = await city_crud.get_city_by_id(db=db, city_id=city_id)
        if db_city is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"City with id {city_id} not found.",
            )
    db_temperatures = await crud.get_temperatures(db=db, city_id=city_id)
    return db_temperatures
