from fastapi import FastAPI

from city.router import router as city_router
from settings import settings
from temperature.router import router as temperature_router

app = FastAPI(title=settings.PROJECT_NAME)

app.include_router(city_router)
app.include_router(temperature_router)


@app.get("/", tags=["health"])
async def root() -> dict[str, str]:
    return {"message": "City Temperature Management API is running"}
