from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from city import crud, models, schemas
from dependencies import get_db

router = APIRouter(prefix="/cities", tags=["cities"])


def get_city_or_404(
    city_id: int, db: Session = Depends(get_db)
) -> models.City:
    """Dependency: load a city by id or return 404."""
    db_city = crud.get_city(db, city_id)
    if db_city is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="City not found"
        )
    return db_city


@router.post(
    "/", response_model=schemas.City, status_code=status.HTTP_201_CREATED
)
def create_city(
    city: schemas.CityCreate, db: Session = Depends(get_db)
) -> models.City:
    if crud.get_city_by_name(db, city.name):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="City with this name already exists",
        )
    return crud.create_city(db, city)


@router.get("/", response_model=list[schemas.City])
def read_cities(
    skip: int = 0, limit: int = 100, db: Session = Depends(get_db)
) -> list[models.City]:
    return crud.get_cities(db, skip=skip, limit=limit)


@router.get("/{city_id}", response_model=schemas.City)
def read_city(
    db_city: models.City = Depends(get_city_or_404),
) -> models.City:
    return db_city


@router.put("/{city_id}", response_model=schemas.City)
def update_city(
    city: schemas.CityUpdate,
    db_city: models.City = Depends(get_city_or_404),
    db: Session = Depends(get_db),
) -> models.City:
    existing = crud.get_city_by_name(db, city.name)
    if existing and existing.id != db_city.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="City with this name already exists",
        )
    return crud.update_city(db, db_city, city)


@router.delete("/{city_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_city(
    db_city: models.City = Depends(get_city_or_404),
    db: Session = Depends(get_db),
) -> None:
    crud.delete_city(db, db_city)
