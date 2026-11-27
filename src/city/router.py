from fastapi import APIRouter, HTTPException, status

from src.city import schemas
from src.dependencies import DBSession
from src.city import crud

router = APIRouter(prefix="/cities", tags=["cities"])


@router.get("", response_model=list[schemas.City])
async def read_cities(
        db: DBSession,
        skip: int = 0,
        limit: int = 10
):
    return await crud.get_all_cities(
        db=db,
        skip=skip,
        limit=limit
    )


@router.post(
    "",
    response_model=schemas.City,
    status_code=status.HTTP_201_CREATED
)
async def create_city(
        db: DBSession,
        city: schemas.CityCreate
):
    db_city = await crud.get_city_by_name(
        db=db,
        city_name=city.name
    )

    if db_city is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"City with name {city.name} already exists."
        )

    return await crud.create_city(
        db=db,
        city=city
    )


@router.get("/{city_id}", response_model=schemas.City)
async def read_city_by_id(
        db: DBSession,
        city_id: int
):
    db_city = await crud.get_city_by_id(
        db=db,
        city_id=city_id
    )

    if db_city is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"City with id {city_id} not found."
        )

    return db_city


@router.put("/{city_id}", response_model=schemas.City)
async def update_city(
        db: DBSession,
        city: schemas.CityUpdate,
        city_id: int
):
    db_city = await crud.get_city_by_name(
        db=db,
        city_name=city.name
    )
    if db_city is not None and db_city.id != city_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"City with name {city.name} already exists."
        )

    updated_city = await crud.update_city(
        db=db,
        city=city,
        city_id=city_id
    )
    if updated_city is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"City with id {city_id} not found."
        )

    return updated_city


@router.delete("/{city_id}", response_model=schemas.City)
async def delete_city(
        db: DBSession,
        city_id: int
):
    db_city = await crud.delete_city(
        db=db,
        city_id=city_id,
    )
    if db_city is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"City with id {city_id} not found."
        )

    return db_city
