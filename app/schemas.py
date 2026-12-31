from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class CityBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    additional_info: str | None = Field(default=None, max_length=500)


class CityCreate(CityBase):
    pass


class CityUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    additional_info: str | None = Field(default=None, max_length=500)


class City(CityBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


class TemperatureBase(BaseModel):
    city_id: int
    date_time: datetime
    temperature: float


class Temperature(TemperatureBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


class TemperatureUpdateSummary(BaseModel):
    updated_cities: int
    failed_cities: list[str]
    records: list[Temperature]
