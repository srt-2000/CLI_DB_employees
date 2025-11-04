"""
Application configuration management.

This module handles environment variables and application settings
using Pydantic Settings for validation and type safety.
"""

import os
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    DB_HOST: str
    DB_PORT: int
    DB_NAME: str
    DB_USER: str
    DB_PASSWORD: str
    DB_LOCAL_CONNECTION: str
    SECRET_KEY: str
    ALGORITHM: str

    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".env")
    )


settings = Settings()


def get_db_url() -> str:
    """
    Construct PostgreSQL database connection URL.

    Returns:
        Database URL in format: postgresql+asyncpg://user:password@host:port/dbname
    """
    return (
        f"postgresql+asyncpg://{settings.DB_USER}:{settings.DB_PASSWORD}@"
        f"{settings.DB_LOCAL_CONNECTION}/{settings.DB_NAME}"
    )


def get_auth_data() -> dict[str, str]:
    """
    Get authentication configuration data.

    Returns:
        Dictionary containing secret key and algorithm for authentication
    """
    return {"secret_key": settings.SECRET_KEY, "algorithm": settings.ALGORITHM}
