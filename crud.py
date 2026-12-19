from sqlalchemy import select
from sqlalchemy.orm import Session

import models
import schemas


def create_city(
    db: Session,
    city: schemas.CityCreate,
) -> models.City:
    db_city = models.City(**city.model_dump())

    db.add(db_city)
    db.commit()
    db.refresh(db_city)

    return db_city


def get_cities(db: Session) -> list[models.City]:
    statement = select(models.City).order_by(models.City.id)
    return list(db.scalars(statement).all())


def get_city(
    db: Session,
    city_id: int,
) -> models.City | None:
    return db.get(models.City, city_id)


def update_city(
    db: Session,
    db_city: models.City,
    city: schemas.CityUpdate,
) -> models.City:
    db_city.name = city.name
    db_city.additional_info = city.additional_info

    db.commit()
    db.refresh(db_city)

    return db_city


def delete_city(
    db: Session,
    db_city: models.City,
) -> None:
    db.delete(db_city)
    db.commit()


def get_city_targets(
    db: Session,
) -> list[tuple[int, str]]:
    statement = select(
        models.City.id,
        models.City.name,
    ).order_by(models.City.id)

    targets = [
        (city_id, name)
        for city_id, name in db.execute(statement)
    ]

    db.rollback()

    return targets


def get_temperatures(
    db: Session,
    city_id: int | None = None,
) -> list[models.Temperature]:
    statement = select(models.Temperature)

    if city_id is not None:
        statement = statement.where(
            models.Temperature.city_id == city_id,
        )

    statement = statement.order_by(models.Temperature.id)

    return list(db.scalars(statement).all())


def create_temperatures(
    db: Session,
    temperatures: list[schemas.TemperatureCreate],
) -> list[models.Temperature]:
    records = [
        models.Temperature(**item.model_dump())
        for item in temperatures
    ]

    db.add_all(records)

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    return records
