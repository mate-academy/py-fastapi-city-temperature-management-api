

from pydantic import BaseModel, ConfigDict, Field


class CityBase(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    additional_info: str | None = Field(default=None)


class City(CityBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


class CityCreate(CityBase):
    pass


class CityUpdate(CityBase):
    pass
