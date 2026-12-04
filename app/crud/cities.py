from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import City
from app.schemas import CityCreate, CityUpdate


async def get_cities(db: AsyncSession) -> list[City]:
    result = await db.execute(select(City).order_by(City.id))
    return list(result.scalars().all())


async def get_city(db: AsyncSession, city_id: int) -> City | None:
    return await db.get(City, city_id)


async def get_city_by_name(db: AsyncSession, name: str) -> City | None:
    result = await db.execute(select(City).where(City.name == name))
    return result.scalar_one_or_none()


async def create_city(db: AsyncSession, city_data: CityCreate) -> City:
    city = City(**city_data.model_dump())
    db.add(city)
    await db.commit()
    await db.refresh(city)
    return city


async def update_city(db: AsyncSession, city: City, city_data: CityUpdate) -> City:
    for field, value in city_data.model_dump(exclude_unset=True).items():
        setattr(city, field, value)
    await db.commit()
    await db.refresh(city)
    return city


async def delete_city(db: AsyncSession, city: City) -> None:
    await db.delete(city)
    await db.commit()
