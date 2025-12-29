from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List, Optional

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Bot Settings
    BOT_TOKEN: str
    TELEGRAM_SECRET_TOKEN: str = Field(description="X-Telegram-Bot-Api-Secret-Token validation")
    OWNER_ID: int = Field(description="Immutable Group Owner ID fail-safe")
    
    # Database Settings
    POSTGRES_USER: str = "admin"
    POSTGRES_PASSWORD: str = "admin"
    POSTGRES_DB: str = "admin_db"
    POSTGRES_HOST: str = "postgres-db"
    POSTGRES_PORT: int = 5432

    @property
    def database_url(self) -> str:
        return f"postgresql+psycopg2://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    # Redis Settings
    REDIS_HOST: str = "redis-cache"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    
    # Moderation Settings
    MOD_ONLY_CHANNEL_ID: Optional[int] = Field(None, description="Private channel for moderator reviews")
    custom_rules: dict = Field(default_factory=dict)

    @property
    def redis_url(self) -> str:
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

settings = Settings()
