from fastapi import FastAPI

from app.routers import cities, temperatures

app = FastAPI(
    title="City Temperature API",
    description="Manage cities and store their current temperatures.",
)

app.include_router(cities.router)
app.include_router(temperatures.router)
