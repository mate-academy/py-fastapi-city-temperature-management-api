from dataclasses import dataclass

import httpx


GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


@dataclass
class WeatherReading:
    city_id: int
    temperature: float


class WeatherService:
    def __init__(self, timeout: float = 10.0) -> None:
        self.timeout = timeout

    async def fetch_temperature(self, city_id: int, city_name: str) -> WeatherReading:
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            geocoding_response = await client.get(GEOCODING_URL, params={"name": city_name, "count": 1})
            geocoding_response.raise_for_status()
            geocoding_data = geocoding_response.json()

            if not geocoding_data.get("results"):
                raise ValueError(f"No coordinates found for city: {city_name}")

            location = geocoding_data["results"][0]
            forecast_response = await client.get(
                FORECAST_URL,
                params={
                    "latitude": location["latitude"],
                    "longitude": location["longitude"],
                    "current": "temperature_2m",
                },
            )
            forecast_response.raise_for_status()
            forecast_data = forecast_response.json()

            try:
                temperature = float(forecast_data["current"]["temperature_2m"])
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError(f"Temperature data unavailable for city: {city_name}") from exc

            return WeatherReading(city_id=city_id, temperature=temperature)
