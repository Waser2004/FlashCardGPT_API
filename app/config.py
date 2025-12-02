from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment or .env files."""

    notion_api_key: str
    notion_page_id: str | None = None
    notion_page_title: str | None = None
    notion_search_limit: int = 10
    max_bulk_create: int = 25
    max_bulk_update: int = 25

    model_config = SettingsConfigDict(
        env_file="secrets.env",
        env_file_encoding="utf-8",
        extra="ignore",
    )
