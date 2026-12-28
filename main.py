from fastapi import FastAPI

from city import router as city_router
from database import Base, engine
from temperature import router as temperature_router

from city import models as city_models
from temperature import models as temperature_models


Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(city_router)
app.include_router(temperature_router)


@app.get("/")
async def root():
    return {"message": "Hello World"}
