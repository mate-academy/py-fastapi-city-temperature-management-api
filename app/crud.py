from sqlalchemy.orm import Session

from app import models, schemas


def get_city(db: Session, city_id: int) -> models.City | None:
    return db.query(models.City).filter(models.City.id == city_id).first()


def get_city_by_name(db: Session, name: str) -> models.City | None:
    return db.query(models.City).filter(models.City.name == name).first()


def get_cities(
    db: Session,
    skip: int = 0,
    limit: int = 100,
) -> list[models.City]:
    return db.query(models.City).offset(skip).limit(limit).all()


def get_all_cities(db: Session) -> list[models.City]:
    return db.query(models.City).order_by(models.City.id).all()


def create_city(db: Session, city: schemas.CityCreate) -> models.City:
    db_city = models.City(
        name=city.name,
        additional_info=city.additional_info,
    )
    db.add(db_city)
    db.commit()
    db.refresh(db_city)
    return db_city


def update_city(
    db: Session,
    db_city: models.City,
    city_update: schemas.CityUpdate,
) -> models.City:
    if city_update.name is not None:
        db_city.name = city_update.name
    if city_update.additional_info is not None:
        db_city.additional_info = city_update.additional_info
    db.commit()
    db.refresh(db_city)
    return db_city


def delete_city(db: Session, db_city: models.City) -> None:
    db.delete(db_city)
    db.commit()


def create_temperature(
    db: Session,
    temp_data: schemas.TemperatureCreate,
) -> models.Temperature:
    db_temp = models.Temperature(
        city_id=temp_data.city_id,
        temperature=temp_data.temperature,
        date_time=temp_data.date_time,
    )
    db.add(db_temp)
    db.commit()
    db.refresh(db_temp)
    return db_temp


def get_temperatures(
    db: Session,
    city_id: int | None = None,
    skip: int = 0,
    limit: int = 100,
) -> list[models.Temperature]:
    query = db.query(models.Temperature)
    if city_id is not None:
        query = query.filter(models.Temperature.city_id == city_id)
    return (
        query.order_by(models.Temperature.date_time.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
