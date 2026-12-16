from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Enterprise AI Data Analysis"
    app_env: str = "development"
    api_prefix: str = "/api/v1"

    openai_api_key: str
    openai_base_url: str = "https://api.deepseek.com"
    openai_model: str = "deepseek-chat"

    cors_origins: list[str] = ["http://localhost:5173"]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()