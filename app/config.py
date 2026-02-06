from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    # Database (split)
    DB_USER: str
    DB_PASSWORD: str
    DB_HOST: str
    DB_PORT: int
    DB_NAME: str

    # Full database URL (REQUIRED)
    DATABASE_URL: str = Field(..., description="SQLAlchemy database URL")

    # App
    DEBUG: bool = False
    WORKER_POLL_INTERVAL: int = 10
    APP_NAME: str = "API Health Monitor"
    APP_VERSION: str = "1.0.0"

    class Config:
        env_file = ".env"
        extra = "forbid"   # prevents silent env mistakes


settings = Settings()
