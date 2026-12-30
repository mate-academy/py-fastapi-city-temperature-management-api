from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "FastAPI city temperature management api"
    DATABASE_URL: str = "sqlite+aiosqlite:///./city_temperature.db"

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True)


settings = Settings()
