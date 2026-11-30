from datetime import datetime

from sqlalchemy.orm import Session

from temperature import models


def get_temperatures(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    city_id: int | None = None,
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


def create_temperatures(
    db: Session, temperatures: dict[int, float], date_time: datetime
) -> None:
    db.add_all(
        models.Temperature(
            city_id=city_id, date_time=date_time, temperature=value
        )
        for city_id, value in temperatures.items()
    )
    db.commit()
