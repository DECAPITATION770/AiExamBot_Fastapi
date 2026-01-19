from typing import List, Any
import json
from pydantic_settings import BaseSettings
from pydantic import Field

class AppConfig(BaseSettings):
    TELEGRAM_BOT_TOKEN: str
    WEBHOOK_URL: str | None = None

    ADMIN_USER_ID: List[int] = Field(default_factory=list)

    DB_NAME: str | None = None
    REDIS_HOST: str | None = None
    REDIS_PORT: int | None = None

    BACKEND_URL: str | None = "http://localhost:8000"

    BONUS_STATUS_FOR_ACCEPT_SCRIPT: int = 5
    DISCOUNT_FOR_ACCEPT_SCRIPT: float = 0.8

    # WEBHOOK_BASE_URL: str = None
    BACKEND_API_KEY: str

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "allow"


settings = AppConfig()
