from sqlalchemy.orm import Session
from typing import Optional
import app.models as models
import app.schemas as schemas


# --- Cities ---
def get_city(db: Session, city_id: int):
    return db.query(models.City).filter(models.City.id == city_id).first()


def get_city_by_name(db: Session, name: str):
    return db.query(models.City).filter(models.City.name == name).first()


def get_cities(db: Session, skip: int = 0, limit: Optional[int] = None):
    query = db.query(models.City).offset(skip)
    if limit is not None:
        query = query.limit(limit)
    return query.all()


def create_city(db: Session, city: schemas.CityCreate):
    db_city = models.City(name=city.name, additional_info=city.additional_info)
    db.add(db_city)
    db.commit()
    db.refresh(db_city)
    return db_city


def delete_city(db: Session, city_id: int):
    db_city = db.query(models.City).filter(models.City.id == city_id).first()
    if db_city:
        db.delete(db_city)
        db.commit()
    return db_city


def create_temperature(
    db: Session, temp: schemas.TemperatureCreate, city_id: int
):
    db_temp = models.Temperature(
        temperature=temp.temperature, city_id=city_id
    )
    db.add(db_temp)
    db.commit()
    db.refresh(db_temp)
    return db_temp


def get_temperatures(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    city_id: Optional[int] = None,
):
    query = db.query(models.Temperature)
    if city_id is not None:
        query = query.filter(models.Temperature.city_id == city_id)
    return query.offset(skip).limit(limit).all()
