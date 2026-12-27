import asyncio
from datetime import datetime, timezone
import logging

import httpx
from sqlalchemy.orm import Session

from app.core.config import settings
from app.crud import city as city_crud
from app.crud import temperature as temp_crud
from app.models.city import City
from app.schemas.temperature import (
    CityTemperatureUpdateError,
    Temperature,
    TemperatureUpdateSummary,
)

logger = logging.getLogger(__name__)


class WeatherServiceError(Exception):
    """Raised when an external weather API request fails or returns invalid data."""


class OpenMeteoService:
    def __init__(
        self,
        geocoding_url: str = settings.geocoding_url,
        forecast_url: str = settings.forecast_url,
        timeout_seconds: float = settings.weather_timeout_seconds,
    ) -> None:
        self.geocoding_url = geocoding_url
        self.forecast_url = forecast_url
        self.timeout_seconds = timeout_seconds

    async def geocode_city(self, client: httpx.AsyncClient, city_name: str) -> tuple[float, float]:
        response = await client.get(
            self.geocoding_url,
            params={"name": city_name, "count": 1, "language": "en", "format": "json"},
        )
        response.raise_for_status()
        payload = response.json()
        results = payload.get("results") or []
        if not results:
            raise WeatherServiceError(f"Could not find coordinates for city '{city_name}'.")
        top = results[0]
        return float(top["latitude"]), float(top["longitude"])

    async def fetch_current_temperature(
        self,
        client: httpx.AsyncClient,
        latitude: float,
        longitude: float,
    ) -> tuple[float, datetime]:
        response = await client.get(
            self.forecast_url,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": "temperature_2m",
            },
        )
        response.raise_for_status()
        payload = response.json()
        current = payload.get("current") or {}
        if "temperature_2m" not in current:
            raise WeatherServiceError("Weather response missing 'temperature_2m'.")

        temp_value = float(current["temperature_2m"])
        raw_time = current.get("time")
        recorded_at = datetime.now(timezone.utc)
        if isinstance(raw_time, str):
            try:
                parsed = datetime.fromisoformat(raw_time)
                recorded_at = (
                    parsed.replace(tzinfo=timezone.utc)
                    if parsed.tzinfo is None
                    else parsed.astimezone(timezone.utc)
                )
            except ValueError:
                logger.warning("Could not parse Open-Meteo timestamp '%s'; using UTC now.", raw_time)

        return temp_value, recorded_at

    async def _fetch_for_city(
        self,
        client: httpx.AsyncClient,
        city: City,
    ) -> tuple[int, float, datetime, float | None, float | None]:
        lat, lon = city.latitude, city.longitude
        updated_coords: tuple[float, float] | None = None
        if lat is None or lon is None:
            lat, lon = await self.geocode_city(client, city.name)
            updated_coords = (lat, lon)

        temp_value, recorded_at = await self.fetch_current_temperature(client, lat, lon)
        return (
            city.id,
            temp_value,
            recorded_at,
            updated_coords[0] if updated_coords else None,
            updated_coords[1] if updated_coords else None,
        )

    async def update_all_cities_temperatures(
        self,
        db: Session,
        cities: list[City],
    ) -> TemperatureUpdateSummary:
        if not cities:
            return TemperatureUpdateSummary(
                total_cities=0,
                updated_count=0,
                failed_count=0,
                records=[],
                errors=[],
            )

        city_map = {c.id: c for c in cities}
        records: list[Temperature] = []
        errors: list[CityTemperatureUpdateError] = []

        async with httpx.AsyncClient(timeout=self.timeout_seconds) as client:
            tasks = [self._fetch_for_city(client, city) for city in cities]
            results = await asyncio.gather(*tasks, return_exceptions=True)

        for city in cities:
            outcome = results[list(city_map.keys()).index(city.id)]
            if isinstance(outcome, Exception):
                logger.exception("Failed to update temperature for city %s", city.name)
                errors.append(
                    CityTemperatureUpdateError(
                        city_id=city.id,
                        city_name=city.name,
                        error=str(outcome) or outcome.__class__.__name__,
                    )
                )
                continue

            city_id, temp_value, recorded_at, new_lat, new_lon = outcome
            db_city = city_map[city_id]
            if new_lat is not None and new_lon is not None:
                city_crud.update_city_coordinates(db, db_city, new_lat, new_lon)

            db_temp = temp_crud.create_temperature(
                db=db,
                city_id=city_id,
                temperature=temp_value,
                date_time=recorded_at,
            )
            records.append(Temperature.model_validate(db_temp))

        return TemperatureUpdateSummary(
            total_cities=len(cities),
            updated_count=len(records),
            failed_count=len(errors),
            records=records,
            errors=errors,
        )
