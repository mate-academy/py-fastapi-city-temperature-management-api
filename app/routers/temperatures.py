import asyncio
from fastapi import APIRouter, Depends, HTTPException, Query
import httpx
from sqlalchemy.orm import Session

from app import crud, schemas
from app.database import get_db
from app.services.weather import fetch_current_temperature

router = APIRouter(prefix="/temperatures", tags=["Temperatures"])


@router.post("/update", response_model=schemas.TemperatureUpdateSummary)
async def update_temperatures(db: Session = Depends(get_db)):
    cities = crud.get_cities(db)
    if not cities:
        raise HTTPException(status_code=404, detail="No cities found in database")

    timeout = httpx.Timeout(10.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        tasks = [fetch_current_temperature(client, city.name) for city in cities]
        results = await asyncio.gather(*tasks, return_exceptions=True)

    records: list[schemas.Temperature] = []
    failed_cities: list[str] = []

    for city, result in zip(cities, results):
        if isinstance(result, Exception):
            failed_cities.append(city.name)
            continue
        db_record = crud.create_temperature(db, city_id=city.id, temperature_value=result)
        records.append(schemas.Temperature.model_validate(db_record))

    return schemas.TemperatureUpdateSummary(
        updated_cities=len(records),
        failed_cities=failed_cities,
        records=records,
    )


@router.get("", response_model=list[schemas.Temperature])
def list_temperatures(
    city_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
):
    if city_id is not None and crud.get_city(db, city_id) is None:
        raise HTTPException(status_code=404, detail="City not found")
    return crud.get_temperatures(db, city_id=city_id)
