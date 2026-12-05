import asyncio

import httpx

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


class WeatherFetchError(Exception):
    pass


async def fetch_temperature(client: httpx.AsyncClient, city_name: str) -> float:
    geo = await client.get(GEOCODING_URL, params={"name": city_name, "count": 1})
    geo.raise_for_status()
    results = geo.json().get("results")
    if not results:
        raise WeatherFetchError(f"City '{city_name}' not found")

    weather = await client.get(
        FORECAST_URL,
        params={
            "latitude": results[0]["latitude"],
            "longitude": results[0]["longitude"],
            "current": "temperature_2m",
        },
    )
    weather.raise_for_status()
    return weather.json()["current"]["temperature_2m"]


async def fetch_all(city_names: list[str]) -> list[float | Exception]:
    async with httpx.AsyncClient(timeout=10) as client:
        return await asyncio.gather(
            *(fetch_temperature(client, name) for name in city_names),
            return_exceptions=True,
        )
