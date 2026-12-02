from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import httpx

from schemas.temperature import Temperature, TemperatureCreate
from crud.crud_temperature import get_temperatures, create_temperature
from crud.crud_city import get_cities
from database import get_db

router = APIRouter(prefix="/temperatures", tags=["Temperatures"])


@router.get("/", response_model=List[Temperature])
def read_temperatures(
        city_id: Optional[int] = None,
        skip: int = 0,
        limit: int = 100,
        db: Session = Depends(get_db)
):
    """Retrieve a paginated list of temperature
    records, optionally filtered by city ID."""
    return get_temperatures(db, city_id=city_id, skip=skip, limit=limit)


@router.post("/update", status_code=status.HTTP_201_CREATED)
async def update_temperatures_from_external_api(db: Session = Depends(get_db)):
    """
    Fetch current temperature for all
    cities in the database from Open-Meteo API
    asynchronously and store records in the database.
    """
    cities = get_cities(db)
    if not cities:
        raise HTTPException(
            status_code=404,
            detail="No cities found in database"
        )

    updated_records = []

    async with httpx.AsyncClient() as client:
        for city in cities:
            try:
                geo_url = (f"https://geocoding-api.open-meteo.com/v1/"
                           f"search?name={city.name}&count=1")
                geo_response = await client.get(geo_url)
                geo_data = geo_response.json()

                if not geo_data.get("results"):
                    continue

                location = geo_data["results"][0]
                lat = location["latitude"]
                lon = location["longitude"]

                weather_url = (f"https://api.open-meteo.com/v1"
                               f"/forecast?latitude={lat}&longitude="
                               f"{lon}&current_weather=true")
                weather_response = await client.get(weather_url)
                weather_data = weather_response.json()

                current_temp = weather_data.get(
                    "current_weather", {}
                ).get("temperature")

                if current_temp is not None:
                    temperature_data = TemperatureCreate(
                        date_time=datetime.now(),
                        temperature=float(current_temp)
                    )
                    new_record = create_temperature(
                        db=db,
                        temperature=temperature_data,
                        city_id=city.id
                    )
                    updated_records.append(new_record)

            except Exception as e:
                print(f"Failed to fetch weather for {city.name}: {e}")

    return {
        "message": "Temperatures updated successfully from external API",
        "count": len(updated_records),
        "updated_cities": [record.city_id for record in updated_records]
    }
