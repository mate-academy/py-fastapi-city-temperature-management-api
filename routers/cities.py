from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from schemas.city import City, CityCreate, CityUpdate
from crud.crud_city import (
    get_city,
    get_cities,
    create_city,
    update_city,
    delete_city
)
from database import get_db


router = APIRouter(prefix="/cities", tags=["Cities"])


@router.post(
    "/",
    response_model=City,
    status_code=status.HTTP_201_CREATED
)
def create_new_city(city: CityCreate, db: Session = Depends(get_db)):
    """Create a new city record in the database."""
    return create_city(db=db, city=city)


@router.get("/", response_model=List[City])
def read_cities(
        skip: int = 0,
        limit: int = 100,
        db: Session = Depends(get_db)
):
    """Retrieve a paginated list of all cities."""
    return get_cities(db, skip=skip, limit=limit)


@router.get("/{city_id}", response_model=City)
def read_city(city_id: int, db: Session = Depends(get_db)):
    """Retrieve details of a specific city by its ID."""
    db_city = get_city(db, city_id=city_id)

    if not db_city:
        raise HTTPException(status_code=404, detail="City not found")

    return db_city


@router.put("/{city_id}", response_model=City)
def update_existing_city(
        city_id: int,
        city: CityUpdate,
        db: Session = Depends(get_db)
):
    """Update an existing city's details by its ID."""
    db_city = update_city(db=db, city_id=city_id, city=city)

    if not db_city:
        raise HTTPException(status_code=404, detail="City not found")

    return db_city


@router.delete("/{city_id}", response_model=City)
def delete_existing_city(city_id: int, db: Session = Depends(get_db)):
    """Delete a specific city by its ID."""
    db_city = delete_city(db=db, city_id=city_id)

    if not db_city:
        raise HTTPException(status_code=404, detail="City not found")

    return db_city
