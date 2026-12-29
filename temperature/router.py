from fastapi import APIRouter, HTTPException, status

from city import crud as city_crud
from dependencies import DBSession, HTTPXClient
from temperature import schemas, crud, service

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


@router.post(
    "/update",
    response_model=list[schemas.TemperatureRead],
    status_code=status.HTTP_201_CREATED,
)
async def update_temperatures(db: DBSession, client: HTTPXClient):
    cities = await city_crud.get_all_cities(db=db)
    if not cities:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No cities found. Add cities first",
        )

    cities_data = [(city.id, city.name) for city in cities]

    city_temperatures = await service.get_all_cities_temperature(
        client=client,
        cities=cities_data,
    )
    if not city_temperatures:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Failed to fetch temperatures from weather service",
        )

    return await crud.create_temperatures(
        db=db,
        temperatures_data=city_temperatures,
    )
