from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession
)


SQLALCHEMY_DATABASE_URI = "sqlite+aiosqlite:///./city_temperature.db"

engine = create_async_engine(
    SQLALCHEMY_DATABASE_URI,
    echo=False
)

AsyncSessionLocal = async_sessionmaker(
    expire_on_commit=False,
    bind=engine,
    class_=AsyncSession
)

Base = declarative_base()
