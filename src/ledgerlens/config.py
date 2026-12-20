from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

EMBEDDING_DIMENSIONS = 768


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )
    app_name: str = "LedgerLens"
    environment: Literal["development", "test", "production"] = "development"
    debug: bool = False
    llm_api_key: SecretStr
    max_auto_approve_usd: float = 500.0
    gemini_model: str = "gemini-3.5-flash"
    database_url: SecretStr
    gemini_embedding_model: str = "gemini-embedding-001"


@lru_cache
def get_settings() -> Settings:

    return Settings()
