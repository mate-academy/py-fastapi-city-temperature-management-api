import httpx

from src.config import settings

WEATHER_URL = "https://api.weatherapi.com/v1/current.json"


async def fetch_temperature(
        client: httpx.AsyncClient,
        city_name: str
) -> float | None:
    try:
        response = await client.get(
            WEATHER_URL,
            params={
                "key": settings.weather_api_key,
                "q": city_name
            }
        )
        response.raise_for_status()
        data = response.json()
        return data["current"]["temp_c"]
    except (httpx.HTTPError, KeyError):
        return None
