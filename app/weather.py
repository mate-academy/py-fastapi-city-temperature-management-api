import asyncio
from datetime import datetime

import httpx

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


async def fetch_current_temperature(
    client: httpx.AsyncClient,
    city_name: str,
) -> tuple[float, datetime] | None:
    geo_resp = await client.get(
        GEOCODING_URL,
        params={"name": city_name, "count": 1, "language": "en", "format": "json"},
    )
    geo_resp.raise_for_status()
    results = geo_resp.json().get("results") or []
    if not results:
        return None

    lat = results[0]["latitude"]
    lon = results[0]["longitude"]

    weather_resp = await client.get(
        FORECAST_URL,
        params={
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m",
        },
    )
    weather_resp.raise_for_status()
    current = weather_resp.json().get("current") or {}
    temp_value = current.get("temperature_2m")
    time_value = current.get("time")
    if temp_value is None or time_value is None:
        return None

    return float(temp_value), datetime.fromisoformat(time_value)


async def fetch_temperatures_for_cities(
    city_names: list[str],
) -> dict[str, tuple[float, datetime]]:
    timeout = httpx.Timeout(10.0, connect=5.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        tasks = [fetch_current_temperature(client, name) for name in city_names]
        results = await asyncio.gather(*tasks, return_exceptions=True)

    fetched: dict[str, tuple[float, datetime]] = {}
    for name, result in zip(city_names, results):
        if isinstance(result, tuple):
            fetched[name] = result
    return fetched
