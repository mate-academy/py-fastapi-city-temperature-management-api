from sqlalchemy.orm import Session

from city import models, schemas


def get_cities(
    db: Session, skip: int = 0, limit: int | None = None
) -> list[models.City]:
    query = db.query(models.City).order_by(models.City.id).offset(skip)
    if limit is not None:
        query = query.limit(limit)
    return query.all()


def get_city(db: Session, city_id: int) -> models.City | None:
    return db.get(models.City, city_id)


def get_city_by_name(db: Session, name: str) -> models.City | None:
    return db.query(models.City).filter(models.City.name == name).first()


def create_city(db: Session, city: schemas.CityCreate) -> models.City:
    db_city = models.City(**city.model_dump())
    db.add(db_city)
    db.commit()
    db.refresh(db_city)
    return db_city


def update_city(
    db: Session, db_city: models.City, city: schemas.CityUpdate
) -> models.City:
    for field, value in city.model_dump().items():
        setattr(db_city, field, value)
    db.commit()
    db.refresh(db_city)
    return db_city


def delete_city(db: Session, db_city: models.City) -> None:
    db.delete(db_city)
    db.commit()
