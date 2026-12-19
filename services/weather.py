import asyncio
from datetime import datetime, timezone

import httpx

import schemas


GEOCODING_URL = (
    "https://geocoding-api.open-meteo.com/v1/search"
)

WEATHER_URL = (
    "https://api.open-meteo.com/v1/forecast"
)


async def fetch_temperature(
    client: httpx.AsyncClient,
    city_id: int,
    city_name: str,
) -> schemas.TemperatureCreate:
    geocoding_response = await client.get(
        GEOCODING_URL,
        params={
            "name": city_name,
            "count": 1,
            "language": "en",
            "format": "json",
        },
    )

    geocoding_response.raise_for_status()

    locations = geocoding_response.json().get("results", [])

    if not locations:
        raise ValueError("City not found in Open-Meteo")

    location = locations[0]

    latitude = location["latitude"]
    longitude = location["longitude"]

    weather_response = await client.get(
        WEATHER_URL,
        params={
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m",
            "temperature_unit": "celsius",
            "timezone": "GMT",
            "timeformat": "unixtime",
        },
    )

    weather_response.raise_for_status()

    current = weather_response.json()["current"]

    date_time = datetime.fromtimestamp(
        current["time"],
        tz=timezone.utc,
    ).replace(tzinfo=None)

    return schemas.TemperatureCreate(
        city_id=city_id,
        date_time=date_time,
        temperature=current["temperature_2m"],
    )


async def fetch_all_temperatures(
    cities: list[tuple[int, str]],
) -> tuple[
    list[schemas.TemperatureCreate],
    list[schemas.TemperatureError],
]:
    semaphore = asyncio.Semaphore(5)

    async with httpx.AsyncClient(timeout=10.0) as client:

        async def fetch_one(
            city_id: int,
            city_name: str,
        ):
            async with semaphore:
                try:
                    return await fetch_temperature(
                        client,
                        city_id,
                        city_name,
                    )
                except (
                    httpx.HTTPError,
                    ValueError,
                    KeyError,
                    TypeError,
                    OverflowError,
                ) as error:
                    return schemas.TemperatureError(
                        city_id=city_id,
                        city_name=city_name,
                        error=str(error),
                    )

        results = await asyncio.gather(
            *(
                fetch_one(city_id, city_name)
                for city_id, city_name in cities
            )
        )

    temperatures = []
    errors = []

    for result in results:
        if isinstance(result, schemas.TemperatureCreate):
            temperatures.append(result)
        else:
            errors.append(result)

    return temperatures, errors
