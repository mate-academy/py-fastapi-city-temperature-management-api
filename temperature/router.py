from fastapi import APIRouter, HTTPException, status

from city import crud as city_crud
from dependencies import DBSession, HTTPXClient
from temperature import schemas, crud

router = APIRouter(prefix="/temperatures", tags=["temperatures"])


@router.get("", response_model=list[schemas.TemperatureRead])
async def get_temperatures(db: DBSession, city_id: int | None = None):
    temperatures =  await crud.get_temperatures(db=db, city_id=city_id)

    if temperatures:
        return temperatures

    if city_id is not None:
        city = await city_crud.get_city_by_id(db=db, city_id=city_id)
        if city is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="City not found",
            )

    return []

@router.post("/update", response_model=list[schemas.TemperatureRead])
async def update_temperatures(db: DBSession, client: HTTPXClient):
    pass
