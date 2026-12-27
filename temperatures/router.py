import asyncio

import httpx
from fastapi import APIRouter, HTTPException, status

from cities.crud import get_cities
from database import DBSession
from temperatures import crud
from temperatures.schemas import Temperature
from temperatures.weather_service import get_current_temperature

router = APIRouter(prefix="/temperatures", tags=["temperatures"])


@router.post("/update", response_model=list[Temperature])
async def update_temperatures(db: DBSession):
    cities = get_cities(db)
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            values = await asyncio.gather(
                *(
                    get_current_temperature(client, city.name)
                    for city in cities
                )
            )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=502, detail="Weather service unavailable"
        ) from exc

    return crud.create_temperatures(
        db, [(city.id, value) for city, value in zip(cities, values)]
    )


@router.get("", response_model=list[Temperature])
def get_temperatures(db: DBSession, city_id: int | None = None):
    return crud.get_temperatures(db, city_id)
