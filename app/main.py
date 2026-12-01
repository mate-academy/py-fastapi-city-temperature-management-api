from fastapi import FastAPI

from app.database import Base, engine
from app.routers import cities, temperatures

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="City Temperature Management API",
    description="API for managing cities and tracking their temperatures.",
    version="1.0.0",
)

app.include_router(cities.router)
app.include_router(temperatures.router)
