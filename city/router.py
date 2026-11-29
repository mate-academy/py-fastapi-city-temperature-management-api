from typing import Sequence

from fastapi import APIRouter, HTTPException, status

from city import crud, models, schemas
from dependencies import DBSession

router = APIRouter(prefix="/cities", tags=["cities"])


async def get_city_or_404(db: DBSession, city_id: int) -> models.DBCity:
    db_city = await crud.get_city(db=db, city_id=city_id)
    if db_city is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="City not found"
        )
    return db_city


async def ensure_name_is_free(
    db: DBSession, name: str, city_id: int | None = None
) -> None:
    db_city = await crud.get_city_by_name(db=db, name=name)
    if db_city is not None and db_city.id != city_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="City with this name already exists",
        )


@router.post(
    "/", response_model=schemas.City, status_code=status.HTTP_201_CREATED
)
async def create_city(
    city: schemas.CityCreate, db: DBSession
) -> models.DBCity:
    await ensure_name_is_free(db=db, name=city.name)
    return await crud.create_city(db=db, city=city)


@router.get("/", response_model=list[schemas.City])
async def read_cities(db: DBSession) -> Sequence[models.DBCity]:
    return await crud.get_cities(db=db)


@router.get("/{city_id}", response_model=schemas.City)
async def read_city(city_id: int, db: DBSession) -> models.DBCity:
    return await get_city_or_404(db=db, city_id=city_id)


@router.put("/{city_id}", response_model=schemas.City)
async def update_city(
    city_id: int, city: schemas.CityUpdate, db: DBSession
) -> models.DBCity:
    db_city = await get_city_or_404(db=db, city_id=city_id)
    await ensure_name_is_free(db=db, name=city.name, city_id=city_id)
    return await crud.update_city(db=db, db_city=db_city, city=city)


@router.delete("/{city_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_city(city_id: int, db: DBSession) -> None:
    db_city = await get_city_or_404(db=db, city_id=city_id)
    await crud.delete_city(db=db, db_city=db_city)
