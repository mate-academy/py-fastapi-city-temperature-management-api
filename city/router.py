from fastapi import APIRouter, status, HTTPException
from sqlalchemy.exc import IntegrityError

from city import schemas, crud
from dependencies import DBSession

router = APIRouter(prefix="/cities", tags=["cities"])


@router.get("", response_model=list[schemas.CityRead])
async def get_cities(db: DBSession):
    return await crud.get_all_cities(db=db)


@router.post(
    "",
    response_model=schemas.CityRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_city(city: schemas.CityCreate, db: DBSession):
    try:
        return await crud.create_city(db=db, city_in=city)
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="City with this name already exists"
        )


@router.get("/{city_id}", response_model=schemas.CityRead)
async def get_city(city_id: int, db: DBSession):
    city = await crud.get_city_by_id(db=db, city_id=city_id)
    if city is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="City not found"
        )
    return city


@router.put("/{city_id}", response_model=schemas.CityRead)
async def update_city(city_id: int, city: schemas.CityCreate, db: DBSession):
    try:
        db_city = await crud.update_city(
            db=db,
            city_id=city_id,
            city_in=city
        )
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="City with this name already exists"
        )

    if db_city is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="City not found"
        )
    return db_city


@router.delete("/{city_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_city(city_id: int, db: DBSession):
    is_deleted =  await crud.delete_city(db=db, city_id=city_id)

    if not is_deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="City not found"
        )
