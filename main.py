from fastapi import FastAPI

from cities.models import City
from temperatures.models import Temperature
from database import Base, engine

from cities.router import router as cities_router
from temperatures.router import router as temperatures_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="City Temperature API")
app.include_router(cities_router)
app.include_router(temperatures_router)
