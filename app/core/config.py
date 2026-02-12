"""Application configuration using Pydantic settings."""
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False)

    # Application
    APP_NAME: str = "AI Newsletter Platform"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Database
    DATABASE_URL: str = "postgresql://newsletter:newsletter@localhost:5432/newsletter_db"
    # For SQLite (development): sqlite:///./newsletter.db

    # API Keys
    GEMINI_API_KEY: str = "placeholder"  # Get from https://aistudio.google.com/app/apikey
    NEWS_API_KEY: Optional[str] = None  # Get from https://newsapi.org
    SENDGRID_API_KEY: str = "SG.placeholder"  # Default for testing

    # Email Configuration
    FROM_EMAIL: str = "newsletter@example.com"
    FROM_NAME: str = "AI Newsletter"

    # Scheduler Configuration
    DAILY_NEWSLETTER_HOUR: int = 5  # 5 AM
    DAILY_NEWSLETTER_MINUTE: int = 0
    WEEKLY_NEWSLETTER_DAY: int = 0  # Monday (0=Monday, 6=Sunday)
    WEEKLY_NEWSLETTER_HOUR: int = 5
    WEEKLY_NEWSLETTER_MINUTE: int = 0

    # Newsletter Configuration
    MAX_ARTICLES_PER_NEWSLETTER: int = 10
    MIN_ARTICLES_PER_NEWSLETTER: int = 5

    # LLM Configuration
    LLM_MODEL: str = "gemini-1.5-flash"  # or "gemini-1.5-pro" for better quality
    LLM_TEMPERATURE: float = 0.7
    LLM_MAX_TOKENS: int = 2000

    # Base URL for unsubscribe links
    BASE_URL: str = "http://localhost:8000"

    # CORS - can be comma-separated string or list
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:8000"]

    @field_validator('CORS_ORIGINS', mode='before')
    @classmethod
    def parse_cors_origins(cls, v):
        """Parse CORS_ORIGINS from comma-separated string to list."""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(',')]
        return v


# Global settings instance
settings = Settings()
