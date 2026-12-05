import httpx
from fastapi import HTTPException


async def fetch_temperature(city_name: str) -> float:
    async with httpx.AsyncClient() as client:
        try:
            geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city_name}&count=1&language=en&format=json"
            geo_response = await client.get(geo_url)
            geo_response.raise_for_status()
            geo_data = geo_response.json()

            results = geo_data.get("results")
            if not isinstance(results, list) or len(results) == 0:
                raise ValueError(f"City '{city_name}' not found.")

            first_result = results[0]
            if not isinstance(first_result, dict):
                raise ValueError("Malformed geocoding response.")

            lat = first_result.get("latitude")
            lon = first_result.get("longitude")

            if not isinstance(lat, (int, float)) or not isinstance(lon, (int, float)):
                raise ValueError("Invalid coordinates in geocoding response.")

            weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
            weather_response = await client.get(weather_url)
            weather_response.raise_for_status()
            weather_data = weather_response.json()

            current_weather = weather_data.get("current_weather")
            if not isinstance(current_weather, dict):
                raise ValueError("Malformed weather response.")

            temperature = current_weather.get("temperature")

            if not isinstance(temperature, (int, float)):
                raise ValueError("Invalid temperature value in weather response.")

            return float(temperature)

        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=e.response.status_code, detail=f"HTTP error: {e}")
        except httpx.RequestError as e:
            raise HTTPException(status_code=503, detail=f"Network error: {e}")
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
