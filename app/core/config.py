from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "dev"  # dev|test|prod
    database_url: str = "postgresql+psycopg://billing:billing@localhost:5432/billing"
    jwt_secret: str = "dev-secret-change-me"
    jwt_expires_minutes: int = 60
    log_level: str = "INFO"
    git_sha: str = "dev"


settings = Settings()
