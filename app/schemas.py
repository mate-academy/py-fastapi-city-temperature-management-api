from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CityCreate(BaseModel):
    """Request body for creating or fully updating a city."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    additional_info: str | None = Field(default=None, max_length=255)


class City(CityCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


class Temperature(BaseModel):
    id: int
    city_id: int
    date_time: datetime
    temperature: float

    model_config = ConfigDict(from_attributes=True)
