from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints


class CityBase(BaseModel):
    name: Annotated[
        str,
        StringConstraints(min_length=1, max_length=255, strip_whitespace=True),
    ]
    additional_info: str | None = None


class City(CityBase):
    model_config = ConfigDict(from_attributes=True)

    id: int


class CityCreate(CityBase):
    pass

