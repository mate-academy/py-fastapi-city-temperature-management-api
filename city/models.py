from datetime import datetime
from typing import List

from sqlalchemy import String, ForeignKey, Float
from sqlalchemy.orm import relationship, Mapped, mapped_column

from database import Base


class DBCity(Base):
    __tablename__ = "city"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    additional_info: Mapped[str] = mapped_column(
        String(255), nullable=False, unique=False
    )
    temperatures: Mapped[List["DBTemperature"]] = relationship(
        "DBTemperature", back_populates="city"
    )


class DBTemperature(Base):
    __tablename__ = "temperature"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    city_id: Mapped[int] = mapped_column(ForeignKey("city.id"), nullable=False)
    date_time: Mapped[datetime] = mapped_column(nullable=False)
    temperature: Mapped[float] = mapped_column(Float, nullable=False)
    city: Mapped["DBCity"] = relationship("DBCity", back_populates="temperatures")
