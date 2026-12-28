from fastapi import APIRouter

from dependencies import DBSession, HTTPXClient
from temperature import schemas

router = APIRouter(prefix="/temperatures", tags=["temperatures"])


@router.get("", response_model=list[schemas.TemperatureRead])
async def get_temperatures(db: DBSession, city_id: int | None = None):
    pass


@router.post("/update", response_model=list[schemas.TemperatureRead])
async def update_temperatures(db: DBSession, client: HTTPXClient):
    pass
