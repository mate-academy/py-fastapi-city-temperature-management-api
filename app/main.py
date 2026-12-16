from fastapi import FastAPI
from contextlib import asynccontextmanager
from .database import init_db
from .routers import cities, temperatures


# We use lifespan to execute code when the application starts.
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: creating tables in the database
    await init_db()
    yield
    # Shutdown: Connection pools can be closed here, if necessary.

app = FastAPI(
    title="Weather & Cities API",
    description="API for managing cities and collecting temperature data",
    version="1.0.0",
    lifespan=lifespan
)

# Connecting routers
app.include_router(cities.router)
app.include_router(temperatures.router)


@app.get("/", tags=["Root"])
async def root():
    return {"message": "Welcome to the Weather API! Go to /docs for Swagger UI."}
