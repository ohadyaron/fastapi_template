# app/core/config.py
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Application Settings
    PROJECT_NAME: str = "Modular Async Backend"
    ENVIRONMENT: str = "local"

    # Database Settings
    DB_HOST: str = Field(default="localhost")
    DB_PORT: int = Field(default=5432)
    DB_USER: str = Field(default="postgres")
    DB_PASSWORD: str = Field(default="password")
    DB_NAME: str = Field(default="app_db")

    @property
    def ASYNC_DATABASE_URL(self) -> str:
        # Use SQLite in-memory DB for tests
        if self.ENVIRONMENT == "test":
            return "sqlite+aiosqlite:///:memory:"
        # Use SQLite file for local development (no PostgreSQL needed)
        elif self.ENVIRONMENT == "local":
            return "sqlite+aiosqlite:///./local_dev.db"
        # PostgreSQL with asyncpg driver for staging/production
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    # AWS Settings for SQS/SNS
    AWS_REGION: str = Field(default="us-east-1")
    AWS_ACCESS_KEY_ID: str = Field(default="test_key")
    AWS_SECRET_ACCESS_KEY: str = Field(default="test_secret")
    TASK_COMPLETED_SNS_ARN: Optional[str] = None  # ARN for task completion notifications

    # Security Settings
    API_KEY: Optional[str] = None  # For API authentication
    SECRET_KEY: str = Field(default="your-secret-key-change-in-production")  # For JWT/sessions
    CORS_ORIGINS: str = Field(default="*")  # Comma-separated list
    ALLOWED_HOSTS: str = Field(default="*")  # Comma-separated list (production only)

    # Redis Settings (optional)
    REDIS_URL: Optional[str] = Field(default=None)  # e.g., "redis://localhost:6379/0"


settings = Settings()
