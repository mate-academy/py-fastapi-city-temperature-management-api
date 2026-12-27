from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routers import cities, temperatures
from app.core.config import settings
from app.db.session import Base, engine
import app.models  # noqa: F401 - ensures metadata includes all models


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
)

app.include_router(cities.router)
app.include_router(temperatures.router)


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}
