from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey
from engine import Base


class Temperature(Base):
    __tablename__ = "temperature"

    id = Column(Integer, primary_key=True)
    city_id = Column(Integer, ForeignKey("city.id"))
    date_time = Column(DateTime)
    temperature = Column(Float)
