from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from city import crud as city_crud
from dependencies import get_db, get_weather_fetcher, WeatherFetcher
from temperature import crud, schemas, service

router = APIRouter(prefix="/temperatures", tags=["temperatures"])

DBSession = Annotated[AsyncSession, Depends(get_db)]
Fetcher = Annotated[WeatherFetcher, Depends(get_weather_fetcher)]


@router.post("/update", response_model=schemas.TemperatureUpdateResult)
async def update_temperatures(db: DBSession, fetcher: Fetcher):
    updated, failed = await service.update_all_temperatures(db, fetcher)
    return {"updated": updated, "failed": failed}


@router.get("", response_model=list[schemas.Temperature])
async def read_temperatures(db: DBSession, city_id: int | None = None):
    if city_id is not None and not await city_crud.get_city_by_id(db, city_id):
        raise HTTPException(status_code=404, detail="City not found")
    return await crud.get_all_temperatures(db, city_id=city_id)
