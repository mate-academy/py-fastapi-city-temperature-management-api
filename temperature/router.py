from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from temperature import schemas, crud as temp_crud
from dependencies import get_db

from city import crud as city_crud

router = APIRouter()


DBDep = Annotated[AsyncSession, Depends(get_db)]


@router.get("/temperatures", response_model=list[schemas.Temperature])
async def get_temperature(db: DBDep, city_id: int | None = None):
    if city_id is not None:
        db_city = await city_crud.get_city_by_id(db, city_id)
        if not db_city:
            raise HTTPException(status_code=404, detail="City not found")

    return await temp_crud.get_all_temperatures(db, city_id)



@router.post("/temperatures/update", response_model=list[schemas.Temperature])
async def update_temperature(db: DBDep):
    return await temp_crud.update_temperature_for_each_city(db)