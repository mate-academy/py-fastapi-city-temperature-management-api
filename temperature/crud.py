from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from city import crud as city_crud
from temperature import models

import httpx


async def get_all_temperatures(
    db: AsyncSession, city_id: int | None = None
) -> list[models.DBTemperature]:
    if city_id is not None:
        temperatures = await db.scalars(select(models.DBTemperature).where(models.DBTemperature.city_id == city_id))
    else:
        temperatures = await db.scalars(select(models.DBTemperature))

    return temperatures.all()

async def get_temperature_by_city_name(city_name: str):
    geo_url = "https://geocoding-api.open-meteo.com/v1/search"
    weather_url = "https://api.open-meteo.com/v1/forecast"

    async with httpx.AsyncClient(timeout=10.0) as client:
        geo_resp = await client.get(
            geo_url, params={"name": city_name, "count": 1, "language": "nen"}
        )
        geo_resp.raise_for_status()
        results = geo_resp.json().get("results")

        if not results:
            raise ValueError(f"City '{city_name}' not found")

        lat = results[0]["latitude"]
        lon = results[0]["longitude"]

        weather_resp = await client.get(
            weather_url,
            params={"latitude": lat, "longitude": lon, "current": "temperature_2m"},
        )
        weather_resp.raise_for_status()
        temp = weather_resp.json()["current"]["temperature_2m"]

        return float(temp)

async def update_temperature_for_each_city(db: AsyncSession) -> list[models.DBTemperature]:
    cities = await city_crud.get_all_cities(db)
    temperatures_list = []
    for city in cities:
        try:
            temperature = await get_temperature_by_city_name(city.name)
        except (ValueError, httpx.HTTPError) as e:
            print(f"Failed to update temperature for '{city.name}': {e}")
            continue

        new_temperature = models.DBTemperature(
            city_id=city.id,
            temperature=temperature
        )

        db.add(new_temperature)
        temperatures_list.append(new_temperature)

    if temperatures_list:
        await db.commit()
        for temp in temperatures_list:
            await db.refresh(temp)

    return temperatures_list
