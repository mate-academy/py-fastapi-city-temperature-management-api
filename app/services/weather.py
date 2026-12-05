import httpx
from fastapi import HTTPException

async def fetch_temperature(city_name: str) -> float:
    async with httpx.AsyncClient() as client:
        try:
            geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city_name}&count=1&language=en&format=json"
            geo_response = await client.get(geo_url)
            geo_response.raise_for_status()
            geo_data = geo_response.json()

            if not geo_data.get("results"):
                raise ValueError(f"City '{city_name}' not found by geocoding API.")

            lat = geo_data["results"][0]["latitude"]
            lon = geo_data["results"][0]["longitude"]

            weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
            weather_response = await client.get(weather_url)
            weather_response.raise_for_status()
            weather_data = weather_response.json()

            if "current_weather" not in weather_data or "temperature" not in weather_data["current_weather"]:
                raise ValueError(f"Unexpected response format from weather API for city '{city_name}'.")

            return weather_data["current_weather"]["temperature"]

        except httpx.HTTPStatusError as e:
            raise HTTPException(
                status_code=e.response.status_code,
                detail=f"HTTP error while fetching weather for '{city_name}': {e}"
            )
        except httpx.RequestError as e:
            raise HTTPException(
                status_code=503,
                detail=f"Network error while fetching weather for '{city_name}': {e}"
            )
        except ValueError as e:
            raise HTTPException(
                status_code=400,
                detail=str(e)
            )
