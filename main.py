from fastapi import FastAPI
from routers import cities, temperatures

app = FastAPI(
    title="City & Temperature Management API",
    description="API for managing cities and"
                "tracking their weather temperatures.",
    version="1.0.0"
)

app.include_router(cities.router)
app.include_router(temperatures.router)


@app.get("/")
def root():
    """Root endpoint to check if the API is running."""
    return {"message": "Welcome to the City & Temperature Management API!"}
