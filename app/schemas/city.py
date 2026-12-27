from pydantic import BaseModel, ConfigDict, Field


class CityBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=120, examples=["Berlin"])
    additional_info: str | None = Field(
        default=None,
        max_length=500,
        examples=["Capital of Germany"],
    )


class CityCreate(CityBase):
    pass


class CityUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    additional_info: str | None = Field(default=None, max_length=500)


class City(CityBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    latitude: float | None = None
    longitude: float | None = None
