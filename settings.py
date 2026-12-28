from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "FastAPI City Temperature Management API"

    DATABASE_URL: str | None = "sqlite+aiosqlite:///./city_temperature_management_api.db"

    class Config:
        case_sensitive = True
        env_file = ".env"


settings = Settings()
