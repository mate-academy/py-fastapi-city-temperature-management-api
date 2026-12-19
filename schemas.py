from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, FiniteFloat


class CityBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=255)
    additional_info: str = ""


class CityCreate(CityBase):
    pass


class CityUpdate(CityBase):
    pass


class City(CityBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class TemperatureBase(BaseModel):
    city_id: int
    date_time: datetime
    temperature: FiniteFloat


class TemperatureCreate(TemperatureBase):
    pass


class Temperature(TemperatureBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class TemperatureError(BaseModel):
    city_id: int
    city_name: str
    error: str


class TemperatureUpdateResult(BaseModel):
    updated: int
    failed: list[TemperatureError]
    records: list[Temperature]
