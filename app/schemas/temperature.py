from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class Temperature(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    city_id: int
    date_time: datetime
    temperature: float


class CityTemperatureUpdateError(BaseModel):
    city_id: int
    city_name: str
    error: str


class TemperatureUpdateSummary(BaseModel):
    total_cities: int
    updated_count: int
    failed_count: int
    records: list[Temperature] = Field(default_factory=list)
    errors: list[CityTemperatureUpdateError] = Field(default_factory=list)
