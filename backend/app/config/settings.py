from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Gemini
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-3.5-flash-lite"

    # Database (read-only)
    NEON_DATABASE_URL: str = ""

    # Security
    APP_SECRET_KEY: str = "dev-secret-change-me"
    API_AUTH_TOKEN: str = ""
    ALLOWED_ORIGINS: str = "http://localhost:5173"

    # Execution Limits
    DB_STATEMENT_TIMEOUT_MS: int = 15000
    MAX_QUERY_ROWS: int = 500
    MAX_CHART_POINTS: int = 100
    RATE_LIMIT_PER_MINUTE: int = 30
    ENVIRONMENT: str = "development"

    @property
    def allowed_origins_list(self) -> List[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
