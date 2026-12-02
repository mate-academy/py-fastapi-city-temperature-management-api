from typing import (
    List,
    Annotated,
)

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.ext.asyncio import AsyncSession


from city.crud import get_city_by_id
from get_database import get_db
from temperature.crud import (
    get_all_temperatures_for_specific_city,
    post_temperatures,
    get_all_temperatures,
)

from temperature.schemas import Temperature


temperature_router = APIRouter()


@temperature_router.get("/temperatures/", response_model=List[Temperature])
async def read_temperatures(
        db: Annotated[AsyncSession, Depends(get_db)],
        city_id: int | None = None,
):
    if city_id is None:
        return await get_all_temperatures(db=db)

    bd_city = await get_city_by_id(db=db, city_id=city_id)

    if not bd_city:
        raise HTTPException(
            status_code=404,
            detail="City not found"
        )

    return await get_all_temperatures_for_specific_city(
        db=db,
        city_id=city_id
    )

@temperature_router.post("/temperatures/update", response_model=List[Temperature])
async def create_temperature(db: Annotated[AsyncSession, Depends(get_db)]):
    return await post_temperatures(db=db)
