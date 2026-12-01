from typing import Optional

import httpx
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import crud, models, schemas
from app.database import get_db
from app.weather_service import fetch_city_temperature

router = APIRouter(prefix="/temperatures", tags=["Temperatures"])


@router.post(
    "/update",
    response_model=list[schemas.Temperature],
    status_code=status.HTTP_201_CREATED,
)
async def update_temperatures(
    db: Session = Depends(get_db),
) -> list[models.Temperature]:
    cities = crud.get_cities(db=db, limit=1000)
    if not cities:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No cities found in database",
        )

    created_records: list[models.Temperature] = []
    for city in cities:
        try:
            current_temp = await fetch_city_temperature(city.name)
        except httpx.HTTPError as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Weather service error for {city.name}: {exc}",
            ) from exc

        if current_temp is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Weather data not found for city: {city.name}",
            )

        record = crud.create_temperature(
            db=db,
            city_id=city.id,
            temperature=current_temp,
        )
        created_records.append(record)

    return created_records


@router.get("", response_model=list[schemas.Temperature])
def read_temperatures(
    city_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
) -> list[models.Temperature]:
    if city_id is not None:
        db_city = crud.get_city(db=db, city_id=city_id)
        if db_city is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="City not found",
            )
    return crud.get_temperatures(
        db=db,
        city_id=city_id,
        skip=skip,
        limit=limit,
    )
