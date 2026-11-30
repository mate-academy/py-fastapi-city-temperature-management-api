import asyncio

import httpx

from city.models import City

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
REQUEST_TIMEOUT_SECONDS = 10


class WeatherServiceError(Exception):
    """Raised when the temperature for a city cannot be fetched."""


async def fetch_temperature(
    client: httpx.AsyncClient, city_name: str
) -> float:
    """Find the city's coordinates, then fetch its current temperature."""
    geo_response = await client.get(
        GEOCODING_URL, params={"name": city_name, "count": 1}
    )
    geo_response.raise_for_status()
    results = geo_response.json().get("results")
    if not results:
        raise WeatherServiceError(f"City '{city_name}' was not found")

    weather_response = await client.get(
        WEATHER_URL,
        params={
            "latitude": results[0]["latitude"],
            "longitude": results[0]["longitude"],
            "current": "temperature_2m",
        },
    )
    weather_response.raise_for_status()
    return weather_response.json()["current"]["temperature_2m"]


async def fetch_temperatures(
    cities: list[City],
) -> tuple[dict[int, float], list[str]]:
    """Fetch temperatures for all cities concurrently.

    Returns a dict {city_id: temperature} for successful cities
    and a list of names of cities that failed.
    """
    async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT_SECONDS) as client:
        results = await asyncio.gather(
            *(fetch_temperature(client, city.name) for city in cities),
            return_exceptions=True,
        )

    temperatures: dict[int, float] = {}
    failed: list[str] = []
    for city, result in zip(cities, results):
        if isinstance(result, Exception):
            failed.append(city.name)
        else:
            temperatures[city.id] = result
    return temperatures, failed
