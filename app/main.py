from collections.abc import Generator

from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy.orm import Session

from app import crud, models, schemas, weather
from app.database import SessionLocal, engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="City Temperature Management API")


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post(
    "/cities",
    response_model=schemas.City,
    status_code=status.HTTP_201_CREATED,
)
def create_city(
    city: schemas.CityCreate,
    db: Session = Depends(get_db),
) -> models.City:
    if crud.get_city_by_name(db, name=city.name):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="City with this name already exists",
        )
    return crud.create_city(db=db, city=city)


@app.get("/cities", response_model=list[schemas.City])
def read_cities(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=1000),
    db: Session = Depends(get_db),
) -> list[models.City]:
    return crud.get_cities(db=db, skip=skip, limit=limit)


@app.get("/cities/{city_id}", response_model=schemas.City)
def read_city(
    city_id: int,
    db: Session = Depends(get_db),
) -> models.City:
    db_city = crud.get_city(db=db, city_id=city_id)
    if db_city is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="City not found",
        )
    return db_city


@app.put("/cities/{city_id}", response_model=schemas.City)
def update_city(
    city_id: int,
    city_update: schemas.CityUpdate,
    db: Session = Depends(get_db),
) -> models.City:
    db_city = crud.get_city(db=db, city_id=city_id)
    if db_city is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="City not found",
        )
    if city_update.name and city_update.name != db_city.name:
        existing = crud.get_city_by_name(db, name=city_update.name)
        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="City with this name already exists",
            )
    return crud.update_city(db=db, db_city=db_city, city_update=city_update)


@app.delete("/cities/{city_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_city(
    city_id: int,
    db: Session = Depends(get_db),
) -> None:
    db_city = crud.get_city(db=db, city_id=city_id)
    if db_city is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="City not found",
        )
    crud.delete_city(db=db, db_city=db_city)


@app.post(
    "/temperatures/update",
    response_model=list[schemas.Temperature],
    status_code=status.HTTP_201_CREATED,
)
async def update_temperatures(
    db: Session = Depends(get_db),
) -> list[models.Temperature]:
    cities = crud.get_all_cities(db=db)
    if not cities:
        return []

    city_names = [city.name for city in cities]
    fetched = await weather.fetch_temperatures_for_cities(city_names)

    missing_cities = [city.name for city in cities if city.name not in fetched]
    if missing_cities:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail={
                "message": "Failed to fetch temperature for all cities",
                "missing_cities": missing_cities,
            },
        )

    saved_records: list[models.Temperature] = []
    for city in cities:
        temp_value, measured_at = fetched[city.name]
        record = crud.create_temperature(
            db=db,
            temp_data=schemas.TemperatureCreate(
                city_id=city.id,
                temperature=temp_value,
                date_time=measured_at,
            ),
        )
        saved_records.append(record)

    return saved_records


@app.get("/temperatures", response_model=list[schemas.Temperature])
def read_temperatures(
    city_id: int | None = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=1000),
    db: Session = Depends(get_db),
) -> list[models.Temperature]:
    return crud.get_temperatures(
        db=db,
        city_id=city_id,
        skip=skip,
        limit=limit,
    )
