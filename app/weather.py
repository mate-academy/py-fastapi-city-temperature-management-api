"""Current temperatures from Open-Meteo (free, no API key required).

Each city needs two requests: geocoding (name -> coordinates), then forecast
(coordinates -> current temperature).
"""

import logging

import httpx

logger = logging.getLogger(__name__)

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


async def fetch_current_temperatures(cities: list[tuple[int, str]]) -> list[tuple[int, float]]:
    """Return (city_id, temperature) for every city that could be resolved.

    Cities whose name matches nothing are skipped with a warning.
    Raises httpx.HTTPError or ValueError if the weather API fails.
    """
    readings = []
    async with httpx.AsyncClient(timeout=10.0) as client:
        for city_id, city_name in cities:
            geo = await client.get(
                GEOCODING_URL,
                params={"name": city_name, "count": 1, "language": "en", "format": "json"},
            )
            geo.raise_for_status()
            results = geo.json().get("results")
            if not results:
                logger.warning("No coordinates found for city %r (id=%s); skipping", city_name, city_id)
                continue

            top_match = results[0]
            forecast = await client.get(
                FORECAST_URL,
                params={
                    "latitude": top_match["latitude"],
                    "longitude": top_match["longitude"],
                    "current": "temperature_2m",
                },
            )
            forecast.raise_for_status()
            temperature = forecast.json().get("current", {}).get("temperature_2m")
            if temperature is None:
                logger.warning("No current temperature for city %r (id=%s); skipping", city_name, city_id)
                continue

            readings.append((city_id, float(temperature)))
    return readings
