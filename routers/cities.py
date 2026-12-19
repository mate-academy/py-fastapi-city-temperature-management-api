from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

import crud
import schemas

from database import get_db


router = APIRouter(
    prefix="/cities",
    tags=["Cities"],
)


@router.post(
    "",
    response_model=schemas.City,
    status_code=201,
)
def create_city(
    city: schemas.CityCreate,
    db: Session = Depends(get_db),
):
    return crud.create_city(db, city)


@router.get("", response_model=list[schemas.City])
def read_cities(
    db: Session = Depends(get_db),
):
    return crud.get_cities(db)


@router.get("/{city_id}", response_model=schemas.City)
def read_city(
    city_id: int,
    db: Session = Depends(get_db),
):
    db_city = crud.get_city(db, city_id)

    if db_city is None:
        raise HTTPException(
            status_code=404,
            detail="City not found",
        )

    return db_city


@router.put("/{city_id}", response_model=schemas.City)
def update_city(
    city_id: int,
    city: schemas.CityUpdate,
    db: Session = Depends(get_db),
):
    db_city = crud.get_city(db, city_id)

    if db_city is None:
        raise HTTPException(
            status_code=404,
            detail="City not found",
        )

    return crud.update_city(db, db_city, city)


@router.delete("/{city_id}", status_code=204)
def delete_city(
    city_id: int,
    db: Session = Depends(get_db),
):
    db_city = crud.get_city(db, city_id)

    if db_city is None:
        raise HTTPException(
            status_code=404,
            detail="City not found",
        )

    crud.delete_city(db, db_city)

    return Response(status_code=204)
