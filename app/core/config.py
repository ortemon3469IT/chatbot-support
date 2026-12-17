from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

MIN_SECRET_KEY_LENGTH = 32
DEFAULT_TOKEN_LIFETIME_MINUTES = 60


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str
    secret_key: str = Field(min_length=MIN_SECRET_KEY_LENGTH)
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = Field(default=DEFAULT_TOKEN_LIFETIME_MINUTES, gt=0)
    cors_origins: str = ""
    log_level: str = "INFO"
    log_file: str = "logs/app.log"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
