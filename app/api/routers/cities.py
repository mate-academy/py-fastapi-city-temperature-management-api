from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.crud import city as city_crud
from app.db.session import get_db
from app.schemas.city import City, CityCreate, CityUpdate

router = APIRouter(prefix="/cities", tags=["Cities"])


@router.post("", response_model=City, status_code=status.HTTP_201_CREATED)
def create_city(city_in: CityCreate, db: Session = Depends(get_db)) -> City:
    if city_crud.get_city_by_name(db, city_in.name):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"City '{city_in.name}' already exists.",
        )
    return city_crud.create_city(db=db, city_in=city_in)


@router.get("", response_model=list[City])
def list_cities(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
) -> list[City]:
    return city_crud.get_cities(db=db, skip=skip, limit=limit)


@router.get("/{city_id}", response_model=City)
def get_city(city_id: int, db: Session = Depends(get_db)) -> City:
    db_city = city_crud.get_city(db=db, city_id=city_id)
    if db_city is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="City not found.")
    return db_city


@router.put("/{city_id}", response_model=City)
def update_city(
    city_id: int,
    city_in: CityUpdate,
    db: Session = Depends(get_db),
) -> City:
    db_city = city_crud.get_city(db=db, city_id=city_id)
    if db_city is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="City not found.")

    if city_in.name is not None:
        conflict = city_crud.get_city_by_name(db, city_in.name)
        if conflict is not None and conflict.id != city_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"City '{city_in.name}' already exists.",
            )

    return city_crud.update_city(db=db, db_city=db_city, city_in=city_in)


@router.delete("/{city_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_city(city_id: int, db: Session = Depends(get_db)) -> None:
    db_city = city_crud.get_city(db=db, city_id=city_id)
    if db_city is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="City not found.")
    city_crud.delete_city(db=db, db_city=db_city)
