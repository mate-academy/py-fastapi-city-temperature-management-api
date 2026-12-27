import asyncio

from app.api.routers import temperatures


def test_update_temperatures_passes_all_cities_to_service(monkeypatch) -> None:
    city_count = 10_001

    def get_cities(db, skip: int, limit: int) -> list[int]:
        return list(range(skip, min(skip + limit, city_count)))

    class WeatherService:
        async def update_all_cities_temperatures(self, db, cities: list[int]) -> list[int]:
            self.cities = cities
            return cities

    monkeypatch.setattr(temperatures.city_crud, "get_cities", get_cities)
    weather_service = WeatherService()

    result = asyncio.run(
        temperatures.update_temperatures(db=object(), weather_service=weather_service)
    )

    assert result == list(range(city_count))
    assert weather_service.cities == list(range(city_count))