from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
import httpx
import asyncio
from datetime import datetime

from app import models, schemas, dependencies

router = APIRouter(prefix="/temperatures", tags=["Temperatures"])


async def fetch_temperature_for_city(city_name: str) -> Optional[float]:
    """An asynchronous function for retrieving the temperature for a single city."""
    url = f"https://wttr.in/{city_name}?format=j1"
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(url)
            response.raise_for_status()
            data = response.json()
            # Parsing JSON from wttr.in
            temp_celsius = float(data["current_condition"][0]["temp_C"])
            return temp_celsius
    except Exception as e:
        # Graceful error handling: if the city is not found or the
        # API is down, we return None
        print(f"Error fetching weather for {city_name}: {e}")
        return None


@router.post("/update", response_model=List[schemas.TemperatureResponse])
async def update_temperatures(db: AsyncSession = Depends(dependencies.get_db)):
    # 1. Retrieve all cities from the database
    result = await db.execute(select(models.City))
    cities = result.scalars().all()

    if not cities:
        raise HTTPException(status_code=404, detail="No cities found in database")

    # 2. Creating a list of asynchronous tasks (Tasks)
    tasks = [fetch_temperature_for_city(city.name) for city in cities]

    # 3. Let’s run them in parallel! asyncio.gather waits for all of them to complete.
    temperatures = await asyncio.gather(*tasks)

    # 4. Saving results to the database
    saved_records = []
    for city, temp in zip(cities, temperatures):
        if temp is not None:
            new_record = models.Temperature(
                city_id=city.id,
                date_time=datetime.utcnow(),
                temperature=temp
            )
            db.add(new_record)
            saved_records.append(new_record)

    await db.commit()

    # Updating objects to retrieve their IDs after the commit
    for record in saved_records:
        await db.refresh(record)

    return saved_records


@router.get("/", response_model=List[schemas.TemperatureResponse])
async def get_temperatures(
        city_id: Optional[int] = Query(None, description="Filter by city ID"),
        db: AsyncSession = Depends(dependencies.get_db)
):
    query = select(models.Temperature)

    # If city_id is provided, we add filtering.
    if city_id is not None:
        query = query.where(models.Temperature.city_id == city_id)

    # Sort by date in descending order (newest first)
    query = query.order_by(models.Temperature.date_time.desc())

    result = await db.execute(query)
    return result.scalars().all()
