from typing import TYPE_CHECKING
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime

from src.database import Base


if TYPE_CHECKING:
    from src.city.models import City


class Temperature(Base):
    __tablename__ = "temperature"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )
    date_time: Mapped[datetime]
    temperature: Mapped[float]
    city_id: Mapped[int] = mapped_column(
        ForeignKey("city.id")
    )
    city: Mapped["City"] = relationship(
        back_populates="temperatures"
    )
