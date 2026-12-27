from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.weather import OpenMeteoService


def get_weather_service() -> OpenMeteoService:
    return OpenMeteoService()


DbSession = Depends(get_db)
WeatherServiceDep = Depends(get_weather_service)
