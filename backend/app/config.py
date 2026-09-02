"""
Configuration management for REVIVE AI application.
Uses Pydantic Settings to load from environment variables and .env files.
"""

import os
from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database configuration
    database_url: str = "sqlite:///./revive.db"

    # Application environment & security
    environment: str = "development"
    demo_mode: bool = True
    secret_key: str = "revive-ai-secret-key"
    log_level: str = "INFO"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:8000"

    # Application metadata
    app_title: str = "REVIVE AI — Revenue Recovery Agent"
    app_description: str = "AI-powered revenue recovery platform"
    app_version: str = "1.0.0"

    def get_cors_origins_list(self) -> List[str]:
        """Parse comma-separated CORS origins."""
        if not self.cors_origins:
            return ["http://localhost:5173", "http://127.0.0.1:5173"]
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    class Config:
        env_file = ".env"
        extra = "ignore"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
