from sqlalchemy import select
from sqlalchemy.orm import Session

from cities.models import City
from cities.schemas import CityCreate


def create_city(db: Session, payload: CityCreate) -> City:
    city = City(**payload.model_dump())

    db.add(city)
    db.commit()
    db.refresh(city)

    return city


def get_cities(db: Session) -> list[City]:
    query = select(City).order_by(City.id)
    return list(db.scalars(query).all())


def get_city_by_id(db: Session, city_id: int) -> City | None:
    query = select(City).where(City.id == city_id)
    return db.scalar(query)


def delete_city(db: Session, city: City) -> None:
    db.delete(city)
    db.commit()
