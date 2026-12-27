import httpx
from sqlalchemy import Sequence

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
