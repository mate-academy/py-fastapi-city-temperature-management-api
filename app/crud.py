from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import City, Temperature
from app.schemas import CityCreate, CityUpdate


def get_cities(db: Session) -> list[City]:
    return list(db.scalars(select(City).order_by(City.id)))


def get_city(db: Session, city_id: int) -> City | None:
    return db.get(City, city_id)


def get_city_by_name(db: Session, name: str) -> City | None:
    return db.scalar(select(City).where(City.name.ilike(name.strip())))


def create_city(db: Session, city_in: CityCreate) -> City:
    city = City(
        name=city_in.name.strip(),
        additional_info=city_in.additional_info,
    )
    db.add(city)
    db.commit()
    db.refresh(city)
    return city


def update_city(db: Session, city: City, city_in: CityUpdate) -> City:
    if city_in.name is not None:
        city.name = city_in.name.strip()
    if city_in.additional_info is not None:
        city.additional_info = city_in.additional_info
    db.commit()
    db.refresh(city)
    return city


def delete_city(db: Session, city: City) -> None:
    db.delete(city)
    db.commit()


def create_temperature(
    db: Session,
    city_id: int,
    temperature_value: float,
    recorded_at: datetime | None = None,
) -> Temperature:
    record = Temperature(
        city_id=city_id,
        temperature=temperature_value,
        date_time=recorded_at or datetime.now(timezone.utc),
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def get_temperatures(db: Session, city_id: int | None = None) -> list[Temperature]:
    stmt = select(Temperature).order_by(Temperature.date_time.desc(), Temperature.id.desc())
    if city_id is not None:
        stmt = stmt.where(Temperature.city_id == city_id)
    return list(db.scalars(stmt))
