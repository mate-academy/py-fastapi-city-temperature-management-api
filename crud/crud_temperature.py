from sqlalchemy.orm import Session
from models.temperature import Temperature
from schemas.temperature import TemperatureCreate, TemperatureUpdate


def get_temperature(db: Session, temperature_id: int):
    return (db.query(Temperature)
            .filter(Temperature.id == temperature_id).first())


def get_temperatures(
        db: Session,
        city_id: int = None,
        skip: int = 0,
        limit: int = 100
):
    query = db.query(Temperature)

    if city_id is not None:
        query = query.filter(Temperature.city_id == city_id)

    return query.offset(skip).limit(limit).all()


def create_temperature(
        db: Session,
        temperature: TemperatureCreate,
        city_id: int
):
    db_temperature = Temperature(
        city_id=city_id,
        date_time=temperature.date_time,
        temperature=temperature.temperature
    )

    db.add(db_temperature)
    db.commit()
    db.refresh(db_temperature)

    return db_temperature


def update_temperature(
        db: Session,
        temperature_id: int,
        temperature: TemperatureUpdate
):
    db_temperature = get_temperature(db, temperature_id)

    if not db_temperature:
        return None
    update_data = temperature.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(db_temperature, key, value)

    db.commit()
    db.refresh(db_temperature)

    return db_temperature


def delete_temperature(db: Session, temperature_id: int):
    db_temperature = get_temperature(db, temperature_id)

    if not db_temperature:
        return None

    db.delete(db_temperature)
    db.commit()

    return db_temperature
