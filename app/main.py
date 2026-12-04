from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import create_tables
from app.routers import cities, temperatures


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_tables()
    yield


app = FastAPI(
    title="City Temperature Management API",
    description="CRUD API for cities and historical temperature records.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(cities.router)
app.include_router(temperatures.router)


@app.get("/", tags=["health"])
async def root():
    return {"message": "City Temperature Management API is running"}
