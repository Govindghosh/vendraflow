import re
from datetime import timedelta
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.constants import DEFAULT_JWT_SECRET_FALLBACK

BACKEND_ROOT = Path(__file__).resolve().parents[2]
_DURATION_RE = re.compile(r"^\s*(\d+)\s*([smhdSMHD]?)\s*$")


def parse_duration(value: str | int, *, default_unit: str = "m") -> timedelta:
    """Parse duration strings like '10m', '7d', '24h', '30s' into a positive timedelta."""
    if isinstance(value, int):
        amount = value
        unit = default_unit
    else:
        match = _DURATION_RE.match(value)
        if not match:
            raise ValueError(f"Invalid duration format: {value!r}")
        amount = int(match.group(1))
        unit = (match.group(2) or default_unit).lower()

    if amount <= 0:
        raise ValueError(f"Duration must be positive: {value!r}")

    if unit == "s":
        return timedelta(seconds=amount)
    if unit == "m":
        return timedelta(minutes=amount)
    if unit == "h":
        return timedelta(hours=amount)
    if unit == "d":
        return timedelta(days=amount)
    raise ValueError(f"Unsupported duration unit {unit!r} in {value!r}")


class Settings(BaseSettings):
    """Application settings loaded from backend/.env and environment variables."""

    model_config = SettingsConfigDict(
        env_file=(str(BACKEND_ROOT / ".env"), ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    PROJECT_NAME: str = "VendraFlow API"
    API_V1_PREFIX: str = "/api/v1"
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"

    DATABASE_URL: str = (
        "postgresql+psycopg://vendraflow:vendraflow_dev_password@localhost:5432/vendraflow"
    )

    JWT_SECRET: str = ""
    JWT_SECRET_KEY: str = DEFAULT_JWT_SECRET_FALLBACK
    JWT_EXPIRES_IN: str = "10m"
    JWT_REFRESH_SECRET: str = ""
    JWT_REFRESH_EXPIRES_IN: str = "7d"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int | None = None
    REFRESH_TOKEN_EXPIRE_MINUTES: int | None = None
    BCRYPT_ROUNDS: int = 10

    AI_PROVIDER: Literal["gemini", "mock"] = "mock"
    GEMINI_API_KEY: str = ""
    GEMINI_PRIMARY_MODEL: str = "gemini-2.5-flash"
    GEMINI_FALLBACK_MODEL: str = "gemini-2.0-flash"
    GEMINI_EMBEDDING_MODEL: str = "text-embedding-004"
    AI_REQUEST_TIMEOUT_SECONDS: int = 30
    AI_MAX_RETRIES: int = 3
    AI_TEMPERATURE: float = 0.1

    MAX_UPLOAD_SIZE_MB: int = 10
    KB_CHUNK_SIZE: int = 600
    KB_CHUNK_OVERLAP: int = 80
    CORS_ORIGINS: str = "http://localhost:3000"
    SEED_DEMO_PASSWORD: str = "VendraDemo!2026"

    @property
    def effective_database_url(self) -> str:
        url = self.DATABASE_URL.strip()
        if url.startswith("postgres://"):
            return f"postgresql+psycopg://{url[len('postgres://'):]}"
        if url.startswith("postgresql://"):
            return f"postgresql+psycopg://{url[len('postgresql://'):]}"
        return url

    @property
    def effective_jwt_secret(self) -> str:
        return self.JWT_SECRET.strip() or self.JWT_SECRET_KEY

    @property
    def effective_jwt_refresh_secret(self) -> str:
        return self.JWT_REFRESH_SECRET.strip() or self.effective_jwt_secret

    @property
    def access_token_ttl(self) -> timedelta:
        if self.ACCESS_TOKEN_EXPIRE_MINUTES is not None:
            return timedelta(minutes=self.ACCESS_TOKEN_EXPIRE_MINUTES)
        return parse_duration(self.JWT_EXPIRES_IN, default_unit="m")

    @property
    def refresh_token_ttl(self) -> timedelta:
        if self.REFRESH_TOKEN_EXPIRE_MINUTES is not None:
            return timedelta(minutes=self.REFRESH_TOKEN_EXPIRE_MINUTES)
        return parse_duration(self.JWT_REFRESH_EXPIRES_IN, default_unit="m")

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
