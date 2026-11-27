from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from src.database import Base
from src.temperature.models import Temperature


class City(Base):
    __tablename__ = "city"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )
    name: Mapped[str] = mapped_column(
        String(100),
        unique=True
    )
    additional_info: Mapped[str | None] = mapped_column(
        String(255),
    )
    temperatures: Mapped[list["Temperature"]] = mapped_column(
        back_populates="city",
        cascade="all, delete-orphan"
    )
