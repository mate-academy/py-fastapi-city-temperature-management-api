from fastapi import APIRouter, HTTPException, Response, status

from cities import crud
from cities.schemas import CityCreate, CityResponse
from database import DBSession

router = APIRouter(prefix="/cities", tags=["cities"])


@router.post("", response_model=CityResponse, status_code=status.HTTP_201_CREATED)
def create_city(payload: CityCreate, db: DBSession):
    return crud.create_city(db, payload)


@router.get("", response_model=list[CityResponse])
def get_cities(db: DBSession):
    return crud.get_cities(db)


@router.delete("/{city_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_city(city_id: int, db: DBSession):
    city = crud.get_city_by_id(db, city_id)
    if city is None:
        raise HTTPException(status_code=404, detail="City not found")
    crud.delete_city(db, city)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
