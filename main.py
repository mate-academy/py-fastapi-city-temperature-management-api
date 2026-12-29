from fastapi import FastAPI

from city import router as city_router
from settings import settings
from temperature import router as temp_router

app = FastAPI(title=settings.PROJECT_NAME)

app.include_router(city_router.router)
app.include_router(temp_router.router)
