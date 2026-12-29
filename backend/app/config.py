"""Application configuration loaded from environment variables and backend/.env."""

from functools import lru_cache
from pathlib import Path
from typing import List

try:
    from pydantic_settings import BaseSettings, SettingsConfigDict # pyright: ignore[reportMissingImports]

    PYDANTIC_SETTINGS_AVAILABLE = True
except ImportError:
    # Compatibility for projects that are still on Pydantic v1.
    # Pydantic v1 provides BaseSettings and its dotenv configuration via
    # an inner Config class instead of model_config.
    from pydantic import BaseSettings

    PYDANTIC_SETTINGS_AVAILABLE = False

    class SettingsConfigDict(dict):
        """Small compatibility alias used only by the Pydantic v2 branch."""


# backend/ directory (two levels above this file: backend/app/config.py)
BACKEND_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BACKEND_DIR / ".env"

_PLACEHOLDER_SECRETS = {
    "",
    "replace-with-a-strong-random-secret-key",
    "changeme",
    "secret",
}


class Settings(BaseSettings):  # pyright: ignore[reportGeneralTypeIssues]
    """Typed application settings loaded from environment variables."""

    app_name: str = "SpendWise API"
    app_env: str = "development"
    debug: bool = True

    database_url: str = f"sqlite:///{(BACKEND_DIR / 'spendwise.db').as_posix()}"

    # Must be set in backend/.env or environment variables before using JWT auth
    jwt_secret_key: str = ""
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 60

    cors_origins: str = (
        "http://127.0.0.1:5500,http://localhost:5500,"
        "http://127.0.0.1:8000,http://localhost:8000"
    )

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    @property
    def cors_origin_list(self) -> List[str]:
        """Parse comma-separated CORS_ORIGINS into a clean list of origins."""
        return [
            origin.strip()
            for origin in self.cors_origins.split(",")
            if origin.strip()
        ]

    @property
    def is_jwt_secret_configured(self) -> bool:
        """Return True if JWT_SECRET_KEY is set to a non-placeholder value."""
        return (
            self.jwt_secret_key.strip().lower() not in _PLACEHOLDER_SECRETS
            and len(self.jwt_secret_key.strip()) >= 16
        )


@lru_cache
def get_settings() -> Settings:
    """Return cached Settings instance so .env is parsed only once."""
    return Settings()
