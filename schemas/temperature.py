from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class TemperatureBase(BaseModel):
    date_time: datetime
    temperature: float


class TemperatureCreate(TemperatureBase):
    pass


class TemperatureUpdate(TemperatureBase):
    date_time: Optional[datetime] = None
    temperature: Optional[float] = None


class Temperature(TemperatureBase):
    id: int
    city_id: int

    model_config = ConfigDict(from_attributes=True)
