from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

import models

from database import engine
from routers import cities, temperatures


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    models.Base.metadata.create_all(bind=engine)
    yield
    engine.dispose()


app = FastAPI(
    title="City and Temperature Management API",
    version="1.0.0",
    lifespan=lifespan,
)


app.include_router(cities.router)
app.include_router(temperatures.router)


@app.get("/")
def root():
    return {
        "message": "City and Temperature Management API",
        "documentation": "/docs",
    }
