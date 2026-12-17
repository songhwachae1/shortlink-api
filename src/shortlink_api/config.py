from functools import lru_cache
from pathlib import Path
from typing import Literal, Self

from pydantic import SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL

_ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class Settings(BaseSettings):
    # API Settings
    PROJECT_NAME: str = "shortlink-api"

    # JWT Authentication
    JWT_ALGORITHM: Literal["HS256"] = "HS256"
    # kid -> HMAC secret, as JSON. Every key verifies; only the active one signs.
    JWT_SIGNING_KEYS: dict[str, SecretStr]
    JWT_ACTIVE_KEY_ID: str
    JWT_ISSUER: str
    ACCESS_TOKEN_TTL: int = 15
    REFRESH_TOKEN_TTL: int = 7
    CLOCK_SKEW_LEEWAY: int = 5

    # Database Configuration
    DB_HOST: str
    DB_USER: str
    DB_PASSWORD: str
    DB_NAME: str
    DB_PORT: str

    model_config = SettingsConfigDict(
        env_file=_ENV_FILE,
        env_file_encoding="utf-8",
        case_sensitive=True,
    )

    @model_validator(mode="after")
    def _check_jwt_keys(self) -> Self:
        if self.JWT_ACTIVE_KEY_ID not in self.JWT_SIGNING_KEYS:
            raise ValueError("JWT_ACTIVE_KEY_ID must be a key of JWT_SIGNING_KEYS")
        # RFC 7518 §3.2: HS256 keys must be at least as long as the hash output.
        for kid, secret in self.JWT_SIGNING_KEYS.items():
            if len(secret.get_secret_value().encode()) < 32:
                raise ValueError(f"JWT signing key {kid!r} must be at least 32 bytes")
        return self

    @property
    def DB_URL(self) -> URL:
        return URL.create(
            "postgresql+asyncpg",
            username=self.DB_USER,
            password=self.DB_PASSWORD,
            host=self.DB_HOST,
            port=int(self.DB_PORT),
            database=self.DB_NAME,
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]  # fields come from env