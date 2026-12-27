from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_weather_service
from app.crud import city as city_crud
from app.crud import temperature as temp_crud
from app.db.session import get_db
from app.schemas.temperature import Temperature, TemperatureUpdateSummary
from app.services.weather import OpenMeteoService

router = APIRouter(prefix="/temperatures", tags=["Temperatures"])


@router.post(
    "/update",
    response_model=TemperatureUpdateSummary,
    status_code=status.HTTP_200_OK,
)
async def update_temperatures(
    db: Session = Depends(get_db),
    weather_service: OpenMeteoService = Depends(get_weather_service),
) -> TemperatureUpdateSummary:
    cities = []
    skip = 0
    limit = 1_000
    while True:
        city_page = city_crud.get_cities(db=db, skip=skip, limit=limit)
        cities.extend(city_page)
        if len(city_page) < limit:
            break
        skip += len(city_page)

    return await weather_service.update_all_cities_temperatures(db=db, cities=cities)


@router.get("", response_model=list[Temperature])
def list_temperatures(
    city_id: int | None = Query(default=None, ge=1),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=1000),
    db: Session = Depends(get_db),
) -> list[Temperature]:
    if city_id is not None and city_crud.get_city(db=db, city_id=city_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="City not found.")
    return temp_crud.get_temperatures(db=db, city_id=city_id, skip=skip, limit=limit)
