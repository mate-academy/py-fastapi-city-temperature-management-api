from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

import app.schemas as schemas
import app.crud as crud
from app.database import get_db
from app.services.weather import fetch_temperature

router = APIRouter(prefix="/temperatures", tags=["temperatures"])


@router.post("/update", response_model=List[schemas.Temperature])
async def update_temperatures(db: Session = Depends(get_db)):
    cities = crud.get_cities(db, limit=1000)  # Беремо всі міста
    if not cities:
        raise HTTPException(status_code=404, detail="No cities in database")

    updated_temps = []
    for city in cities:
        try:
            temp_value = await fetch_temperature(city.name)
            temp_data = schemas.TemperatureCreate(temperature=temp_value)
            db_temp = crud.create_temperature(db, temp_data, city_id=city.id)
            updated_temps.append(db_temp)
        except Exception as e:
            print(f"Error fetching weather for {city.name}: {e}")
            continue

    return updated_temps


@router.get("/", response_model=List[schemas.Temperature])
def read_temperatures(
        skip: int = 0,
        limit: int = 100,
        city_id: int = None,
        db: Session = Depends(get_db)
):
    return crud.get_temperatures(db, skip=skip, limit=limit, city_id=city_id)
