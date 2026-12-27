from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from temperatures.models import Temperature


def create_temperatures(db: Session, readings: list[tuple[int, float]]):
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    records = [
        Temperature(city_id=city_id, temperature=value, date_time=now)
        for city_id, value in readings
    ]
    db.add_all(records)
    db.commit()
    for record in records:
        db.refresh(record)
    return records


def get_temperatures(db: Session, city_id: int | None = None):
    query = select(Temperature).order_by(Temperature.id)
    if city_id is not None:
        query = query.where(Temperature.city_id == city_id)
    return db.scalars(query).all()
