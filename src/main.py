from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.database import Base, engine
from src.city import models as city_models  # noqa: F401
from src.temperature import models as temperature_models  # noqa: F401
from src.city import router as city_router
from src.temperature import router as temperature_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()

app = FastAPI(lifespan=lifespan)

app.include_router(city_router.router)
app.include_router(temperature_router.router)
