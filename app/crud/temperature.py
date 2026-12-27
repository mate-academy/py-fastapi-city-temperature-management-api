from datetime import datetime

from sqlalchemy.orm import Session

from app.models.temperature import Temperature


def create_temperature(
    db: Session,
    city_id: int,
    temperature: float,
    date_time: datetime,
) -> Temperature:
    db_temp = Temperature(
        city_id=city_id,
        temperature=temperature,
        date_time=date_time,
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
) -> list[Temperature]:
    query = db.query(Temperature)
    if city_id is not None:
        query = query.filter(Temperature.city_id == city_id)
    return query.order_by(Temperature.date_time.desc(), Temperature.id.desc()).offset(skip).limit(limit).all()
