import httpx
from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app import models, schemas
from app.database import DBSession
from app.weather import fetch_current_temperatures

router = APIRouter(prefix="/temperatures", tags=["temperatures"])


@router.post("/update", response_model=list[schemas.Temperature])
async def update_temperatures(db: DBSession):
    """Fetch the current temperature for every city and store it as a new record."""
    result = await db.execute(select(models.City).order_by(models.City.id))
    cities = result.scalars().all()
    if not cities:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No cities found in database",
        )

    try:
        readings = await fetch_current_temperatures([(city.id, city.name) for city in cities])
    except (httpx.HTTPError, ValueError) as exc:
        # Nothing is saved unless every request succeeded.
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Could not fetch temperature data from the weather service",
        ) from exc

    records = [
        models.Temperature(city_id=city_id, temperature=temperature)
        for city_id, temperature in readings
    ]
    db.add_all(records)
    await db.commit()
    for record in records:
        await db.refresh(record)  # loads the server-generated date_time
    return records


@router.get("", response_model=list[schemas.Temperature])
async def list_temperatures(db: DBSession, city_id: int | None = None):
    """List all temperature records, or only those of one city when city_id is given."""
    query = select(models.Temperature).order_by(
        models.Temperature.date_time, models.Temperature.id
    )

    if city_id is not None:
        city = await db.get(models.City, city_id)
        if city is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"City with id {city_id} not found",
            )
        query = query.where(models.Temperature.city_id == city_id)

    result = await db.execute(query)
    return result.scalars().all()
