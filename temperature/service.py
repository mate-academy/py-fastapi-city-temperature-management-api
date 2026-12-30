import asyncio
import logging
from collections.abc import Sequence

import httpx

logger = logging.getLogger(__name__)

SEARCH_CITY_COORDS_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


async def get_city_coordinates(
    client: httpx.AsyncClient,
    city_name: str,
) -> tuple[float, float] | None:
    response = await client.get(
        SEARCH_CITY_COORDS_URL,
        params={"name": city_name, "count": 1, "language": "en",
                "format": "json"},
    )
    response.raise_for_status()
    results = response.json().get("results")

    if not results:
        return None

    return results[0]["latitude"], results[0]["longitude"]


async def get_temperature_by_coords(
    client: httpx.AsyncClient,
    latitude: float,
    longitude: float
) -> float:
    response = await client.get(
        WEATHER_URL,
        params={
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m",
        },
    )
    response.raise_for_status()
    return response.json()["current"]["temperature_2m"]


async def get_city_temperature(
    client: httpx.AsyncClient,
    city_name: str,
) -> float | None:
    coords = await get_city_coordinates(client, city_name)
    if coords is None:
        return None

    latitude, longitude = coords
    return await get_temperature_by_coords(client, latitude, longitude)


async def get_all_cities_temperature(
    client: httpx.AsyncClient,
    cities: Sequence[tuple[int, str]],
) -> list[tuple[int, float]]:
    tasks = [get_city_temperature(client, name) for _, name in cities]
    temperatures = await asyncio.gather(*tasks, return_exceptions=True)

    results: list[tuple[int, float]] = []

    for (city_id, city_name), temp in zip(cities, temperatures, strict=True):
        if isinstance(temp, BaseException):
            logger.error(
                "Failed to fetch temperature for %s: %r",
                city_name,
                temp,
            )
        elif temp is None:
            logger.warning("Temperature not found for city: %s", city_name)
        elif isinstance(temp, (int, float)):
            results.append((city_id, float(temp)))

    return results
