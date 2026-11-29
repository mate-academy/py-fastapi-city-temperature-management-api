from typing import Annotated, Sequence

from fastapi import APIRouter, HTTPException, Query, status

from city import crud as city_crud
from dependencies import DBSession, HTTPClient
from temperature import crud, models, schemas

router = APIRouter(prefix="/temperatures", tags=["temperatures"])


@router.post("/update", response_model=schemas.TemperatureUpdateResult)
async def update_temperatures(
    db: DBSession, client: HTTPClient
) -> schemas.TemperatureUpdateResult:
    return await crud.update_temperatures(db=db, client=client)


@router.get("/", response_model=list[schemas.Temperature])
async def read_temperatures(
    db: DBSession,
    city_id: int | None = None,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=1000)] = 100,
) -> Sequence[models.DBTemperature]:
    if city_id is not None:
        if await city_crud.get_city(db=db, city_id=city_id) is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="City not found",
            )
    return await crud.get_temperatures(
        db=db, city_id=city_id, skip=skip, limit=limit
    )
