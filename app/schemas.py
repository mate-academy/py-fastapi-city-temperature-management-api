from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


# --- City Schemas ---
class CityBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=50, description="Название города")
    additional_info: Optional[str] = None


class CityCreate(CityBase):
    pass


class CityUpdate(BaseModel):
    name: Optional[str] = None
    additional_info: Optional[str] = None


class CityResponse(CityBase):
    id: int

    class Config:
        from_attributes = True


# --- Temperature Schemas ---
class TemperatureResponse(BaseModel):
    id: int
    city_id: int
    date_time: datetime
    temperature: float

    class Config:
        from_attributes = True
