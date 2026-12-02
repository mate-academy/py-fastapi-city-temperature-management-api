from typing import Annotated, List

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)

from sqlalchemy.ext.asyncio import AsyncSession

from city.schemas import (
    City,
    CityCreate,
    CityUpdate,
)

from city.crud import (
    get_all_cities,
    get_city_by_id,
    create_new_city,
    get_city_by_name,
    upgrade_city_by_id,
    delete_city_by_id,
)

from get_database import get_db


city_router = APIRouter()

@city_router.get("/cities/", response_model=List[City])
async def read_cities(db: Annotated[AsyncSession, Depends(get_db)]):
    return await get_all_cities(db=db)


@city_router.get("/cities/{city_id}", response_model=City)
async def read_city_by_id(
        db: Annotated[AsyncSession, Depends(get_db)],
        city_id: int
):
    db_city = await get_city_by_id(db=db, city_id=city_id)
    if not db_city:
        raise HTTPException(status_code=404, detail="City not found")
    return db_city


@city_router.post("/cities/", response_model=City)
async def create_city(
        db: Annotated[AsyncSession, Depends(get_db)],
        city: CityCreate
):
    existing_city = await get_city_by_name(db=db, city_name=city.name)
    if existing_city:
        raise HTTPException(status_code=400, detail="City already exists")
    return await create_new_city(db=db, city=city)



@city_router.put("/cities/{city_id}", response_model=City)
async def update_city(
        db: Annotated[AsyncSession, Depends(get_db)],
        city_id: int, city: CityUpdate
):
    existing_city = await get_city_by_id(db=db, city_id=city_id)
    if not existing_city:
        raise HTTPException(status_code=404, detail="City not found")
    existing_city = await upgrade_city_by_id(db=db, city_id=city_id, city=city)
    return existing_city

@city_router.delete("/cities/{city_id}")
async def delete_city(
        db: Annotated[AsyncSession, Depends(get_db)],
        city_id: int
):
    db_city = await delete_city_by_id(db=db, city_id=city_id)
    if not db_city:
        raise HTTPException(status_code=404, detail="City not found")
    return "City successfully deleted"
