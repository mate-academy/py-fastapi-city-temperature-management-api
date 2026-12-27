import httpx

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


async def get_current_temperature(
    client: httpx.AsyncClient,
    city_name: str,
) -> float:
    response = await client.get(
        GEOCODING_URL,
        params={"name": city_name, "count": 1},
    )
    response.raise_for_status()

    locations = response.json().get("results", [])

    if not locations:
        raise ValueError(f"City '{city_name}' not found")

    location = locations[0]

    response = await client.get(
        WEATHER_URL,
        params={
            "latitude": location["latitude"],
            "longitude": location["longitude"],
            "current": "temperature_2m",
        },
    )
    response.raise_for_status()

    return response.json()["current"]["temperature_2m"]
