from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import crud, schemas
from app.database import get_db

router = APIRouter(prefix="/cities", tags=["Cities"])


@router.post("", response_model=schemas.City, status_code=status.HTTP_201_CREATED)
def create_city(city_in: schemas.CityCreate, db: Session = Depends(get_db)):
    if crud.get_city_by_name(db, city_in.name):
        raise HTTPException(status_code=409, detail="City with this name already exists")
    try:
        return crud.create_city(db, city_in)
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Database conflict while creating city") from exc


@router.get("", response_model=list[schemas.City])
def list_cities(db: Session = Depends(get_db)):
    return crud.get_cities(db)


@router.get("/{city_id}", response_model=schemas.City)
def get_city(city_id: int, db: Session = Depends(get_db)):
    city = crud.get_city(db, city_id)
    if not city:
        raise HTTPException(status_code=404, detail="City not found")
    return city


@router.put("/{city_id}", response_model=schemas.City)
def update_city(city_id: int, city_in: schemas.CityUpdate, db: Session = Depends(get_db)):
    city = crud.get_city(db, city_id)
    if not city:
        raise HTTPException(status_code=404, detail="City not found")
    return crud.update_city(db, city, city_in)


@router.delete("/{city_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_city(city_id: int, db: Session = Depends(get_db)):
    city = crud.get_city(db, city_id)
    if not city:
        raise HTTPException(status_code=404, detail="City not found")
    crud.delete_city(db, city)
