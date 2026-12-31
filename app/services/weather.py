import httpx

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


async def fetch_current_temperature(client: httpx.AsyncClient, city_name: str) -> float:
    geo_resp = await client.get(
        GEOCODING_URL,
        params={"name": city_name, "count": 1, "language": "en", "format": "json"},
    )
    geo_resp.raise_for_status()
    geo_data = geo_resp.json()

    results = geo_data.get("results") or []
    if not results:
        raise ValueError(f"City not found in geocoding API: {city_name}")

    lat = results[0]["latitude"]
    lon = results[0]["longitude"]

    weather_resp = await client.get(
        FORECAST_URL,
        params={"latitude": lat, "longitude": lon, "current": "temperature_2m"},
    )
    weather_resp.raise_for_status()
    weather_data = weather_resp.json()

    current = weather_data.get("current") or {}
    if "temperature_2m" not in current:
        raise ValueError(f"Temperature missing in response for: {city_name}")

    return float(current["temperature_2m"])
