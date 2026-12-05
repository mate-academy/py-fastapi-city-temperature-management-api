from typing import AsyncGenerator, Callable, Awaitable

from sqlalchemy.ext.asyncio import AsyncSession

from database import SessionLocal

from temperature.weather_client import fetch_all

WeatherFetcher = Callable[[list[str]], Awaitable[list[float | Exception]]]


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    db = SessionLocal()

    try:
        yield db
    finally:
        await db.close()


def get_weather_fetcher() -> WeatherFetcher:
    return fetch_all
