from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr

from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)


BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    DB_HOST: str = "localhost"

    DB_PORT: int = Field(
        default=5432,
        ge=1,
        le=65535,
    )

    DB_NAME: str

    DB_USER: str

    DB_PASSWORD: SecretStr


@lru_cache
def get_settings() -> Settings:

    return Settings()