from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from city import crud as city_crud
from dependencies import get_db
from temperature import crud, models, schemas
from temperature.service import fetch_temperatures

router = APIRouter(prefix="/temperatures", tags=["temperatures"])


@router.post("/update", response_model=schemas.TemperatureUpdateResult)
async def update_temperatures(
    db: Session = Depends(get_db),
) -> schemas.TemperatureUpdateResult:
    """Fetch the current temperature for every city and store it."""
    cities = city_crud.get_cities(db)
    if not cities:
        return schemas.TemperatureUpdateResult(updated=0, failed=[])

    temperatures, failed = await fetch_temperatures(cities)
    if not temperatures:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Could not fetch the temperature for any city",
        )

    crud.create_temperatures(
        db, temperatures, date_time=datetime.now(timezone.utc)
    )
    return schemas.TemperatureUpdateResult(
        updated=len(temperatures), failed=failed
    )


@router.get("/", response_model=list[schemas.Temperature])
def read_temperatures(
    city_id: int | None = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
) -> list[models.Temperature]:
    if city_id is not None and city_crud.get_city(db, city_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="City not found"
        )
    return crud.get_temperatures(
        db, skip=skip, limit=limit, city_id=city_id
    )
