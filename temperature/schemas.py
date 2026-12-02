import datetime

from pydantic import BaseModel, ConfigDict

from city.schemas import City


class TemperatureBase(BaseModel):
    date_time : datetime.datetime
    temperature : float


class TemperatureCreate(TemperatureBase):
    city_id : int


class Temperature(TemperatureBase):
    id: int
    city_id : int
    city : City

    model_config = ConfigDict(from_attributes=True)
