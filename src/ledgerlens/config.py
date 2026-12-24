from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

EMBEDDING_DIMENSIONS = 768
FALLBACK_STATUS_CODES = {404, 408, 429, 500, 502, 503, 504}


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
    gemini_fallback_models: str = ""
    database_url: SecretStr
    gemini_embedding_model: str = "gemini-embedding-001"
    langfuse_public_key: str | None = None
    langfuse_secret_key: SecretStr | None = None
    langfuse_base_url: str = "https://cloud.langfuse.com"
    cors_origins: str = "http://localhost:5173"

    @property
    def gemini_models(self) -> list[str]:
        candidates = [
            *(model.strip() for model in self.gemini_fallback_models.split(",")),
        ]
        return list(dict.fromkeys(model for model in candidates if model.strip()))

    @property
    def cors_origin_list(self) -> list[str]:
        return list(
            dict.fromkeys(
                origin.strip()
                for origin in self.cors_origins.split(",")
                if origin.strip()
            )
        )


@lru_cache
def get_settings() -> Settings:

    return Settings()
