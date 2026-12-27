from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.city import City
from app.schemas.city import CityCreate, CityUpdate


def get_city(db: Session, city_id: int) -> City | None:
    return db.query(City).filter(City.id == city_id).first()


def get_city_by_name(db: Session, name: str) -> City | None:
    normalized = name.strip().lower()
    return db.query(City).filter(func.lower(City.name) == normalized).first()


def get_cities(db: Session, skip: int = 0, limit: int = 100) -> list[City]:
    return db.query(City).order_by(City.id).offset(skip).limit(limit).all()


def create_city(db: Session, city_in: CityCreate) -> City:
    db_city = City(
        name=city_in.name.strip(),
        additional_info=city_in.additional_info,
    )
    db.add(db_city)
    db.commit()
    db.refresh(db_city)
    return db_city


def update_city(db: Session, db_city: City, city_in: CityUpdate) -> City:
    if city_in.name is not None:
        cleaned_name = city_in.name.strip()
        if cleaned_name != db_city.name:
            # Reset cached coordinates if the city name changes
            db_city.latitude = None
            db_city.longitude = None
        db_city.name = cleaned_name
    if city_in.additional_info is not None:
        db_city.additional_info = city_in.additional_info
    db.commit()
    db.refresh(db_city)
    return db_city


def update_city_coordinates(
    db: Session,
    db_city: City,
    latitude: float,
    longitude: float,
) -> City:
    db_city.latitude = latitude
    db_city.longitude = longitude
    db.commit()
    db.refresh(db_city)
    return db_city


def delete_city(db: Session, db_city: City) -> None:
    db.delete(db_city)
    db.commit()
