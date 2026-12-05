from fastapi import FastAPI
import app.models as models
from app.database import engine
from app.routers import cities, temperatures
from app.routers import cities

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Weather API",
    description="API for managing cities and fetching their temperatures",
    version="1.0.0"
)

app.include_router(cities.router)
app.include_router(temperatures.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Weather API. Go to /docs for documentation."}
