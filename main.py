from fastapi import FastAPI

from city.router import router as city_router
from database import Base, engine
from temperature.router import router as temperature_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="City Temperature Management API")

app.include_router(city_router)
app.include_router(temperature_router)


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "City Temperature Management API. See /docs"}
