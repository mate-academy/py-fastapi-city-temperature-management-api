from typing import Annotated, AsyncGenerator

import httpx
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from database import SessionLocal
from settings import settings


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session


async def get_http_client() -> AsyncGenerator[httpx.AsyncClient, None]:
    async with httpx.AsyncClient(
        timeout=settings.WEATHER_API_TIMEOUT
    ) as client:
        yield client


DBSession = Annotated[AsyncSession, Depends(get_db)]
HTTPClient = Annotated[httpx.AsyncClient, Depends(get_http_client)]
