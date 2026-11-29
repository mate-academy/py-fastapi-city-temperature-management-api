"""Fetching current temperatures from the free Open-Meteo API.

Open-Meteo needs no API key: first the city name is turned into
coordinates (geocoding API), then the current temperature for these
coordinates is requested (forecast API).
"""
import httpx

from settings import settings


class WeatherServiceError(Exception):
    """The temperature for a city could not be fetched."""


async def fetch_current_temperature(
    client: httpx.AsyncClient, city_name: str
) -> float:
    try:
        geo_response = await client.get(
            settings.GEOCODING_API_URL,
            params={"name": city_name, "count": 1},
        )
        geo_response.raise_for_status()
        locations = geo_response.json().get("results")
        if not locations:
            raise WeatherServiceError(f"City '{city_name}' was not found")

        weather_response = await client.get(
            settings.WEATHER_API_URL,
            params={
                "latitude": locations[0]["latitude"],
                "longitude": locations[0]["longitude"],
                "current": "temperature_2m",
            },
        )
        weather_response.raise_for_status()
        return float(weather_response.json()["current"]["temperature_2m"])
    except httpx.HTTPError as error:
        raise WeatherServiceError(
            f"Weather service request failed: {error}"
        ) from error
    except (KeyError, TypeError, ValueError) as error:
        raise WeatherServiceError(
            "Unexpected response from the weather service"
        ) from error
