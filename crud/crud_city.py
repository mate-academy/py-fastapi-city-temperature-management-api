from sqlalchemy.orm import Session
from models.city import City
from schemas.city import CityCreate, CityUpdate


def get_city(db: Session, city_id: int):
    return db.query(City).filter(City.id == city_id).first()


def get_cities(db: Session, skip: int = 0, limit: int = 100):
    return db.query(City).offset(skip).limit(limit).all()


def create_city(db: Session, city: CityCreate):
    db_city = City(name=city.name, additional_info=city.additional_info)

    db.add(db_city)
    db.commit()
    db.refresh(db_city)

    return db_city


def update_city(db: Session, city_id: int, city: CityUpdate):
    db_city = get_city(db, city_id)

    if not db_city:
        return None
    update_data = city.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(db_city, key, value)

    db.commit()
    db.refresh(db_city)

    return db_city


def delete_city(db: Session, city_id: int):
    db_city = get_city(db, city_id)

    if not db_city:
        return None
    db.delete(db_city)
    db.commit()

    return db_city
