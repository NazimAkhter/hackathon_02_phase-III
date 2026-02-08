"""
Configuration settings for the FastAPI backend.

This module uses Pydantic Settings to load environment variables
from .env file with type validation and defaults.
"""

from pydantic_settings import BaseSettings
from pydantic import field_validator
from typing import List


class Settings(BaseSettings):
    """
    Application configuration loaded from environment variables.

    Required environment variables:
    - BETTER_AUTH_SECRET: JWT signing secret (must match frontend)
    - DATABASE_URL: PostgreSQL connection string for Neon
    - OPENAI_API_KEY: OpenAI API key for AI agent

    Optional environment variables:
    - ENVIRONMENT: development, staging, or production (default: development)
    - FRONTEND_URL: Frontend origin for CORS (default: http://localhost:3000)
    - CONVERSATION_HISTORY_LIMIT: Number of messages to include in context (default: 20)
    - AGENT_MODEL: OpenAI model to use (default: gpt-3.5-turbo)
    - AGENT_TEMPERATURE: Temperature for AI responses (default: 0.7)
    """

    # JWT Authentication
    BETTER_AUTH_SECRET: str

    # Database
    DATABASE_URL: str

    # Application Environment
    ENVIRONMENT: str = "development"

    # CORS Configuration
    FRONTEND_URL: str = "http://localhost:3000"

    # OpenAI Agent Configuration
    OPENAI_API_KEY: str
    CONVERSATION_HISTORY_LIMIT: int = 20
    AGENT_MODEL: str = "gpt-3.5-turbo"
    AGENT_TEMPERATURE: float = 0.7

    @field_validator('BETTER_AUTH_SECRET')
    @classmethod
    def validate_auth_secret(cls, v: str) -> str:
        """
        Validate BETTER_AUTH_SECRET meets security requirements.

        Requirements:
        - Must be at least 32 characters long
        - Must not be empty or placeholder value

        Raises:
            ValueError: If secret doesn't meet requirements
        """
        if not v or len(v.strip()) == 0:
            raise ValueError(
                "BETTER_AUTH_SECRET is required. "
                "Generate with: openssl rand -hex 32"
            )

        if len(v) < 32:
            raise ValueError(
                f"BETTER_AUTH_SECRET must be at least 32 characters (got {len(v)}). "
                "Generate with: openssl rand -hex 32"
            )

        # Check for placeholder values
        placeholder_values = [
            "your-secret-here",
            "your-64-character-hex-secret",
            "generate-with-openssl",
            "your-secret-from-frontend"
        ]
        if any(placeholder in v.lower() for placeholder in placeholder_values):
            raise ValueError(
                "BETTER_AUTH_SECRET contains placeholder value. "
                "Generate actual secret with: openssl rand -hex 32"
            )

        return v

    @field_validator('DATABASE_URL')
    @classmethod
    def validate_database_url(cls, v: str) -> str:
        """
        Validate DATABASE_URL is properly formatted.

        Requirements:
        - Must not be empty
        - Must start with postgresql://

        Raises:
            ValueError: If URL is invalid
        """
        if not v or len(v.strip()) == 0:
            raise ValueError(
                "DATABASE_URL is required. "
                "Get from Neon Console: https://console.neon.tech"
            )

        if not v.startswith("postgresql://"):
            raise ValueError(
                "DATABASE_URL must start with postgresql:// "
                "(Neon PostgreSQL connection string)"
            )

        return v

    @field_validator('OPENAI_API_KEY')
    @classmethod
    def validate_openai_key(cls, v: str) -> str:
        """
        Validate OPENAI_API_KEY is properly formatted.

        Requirements:
        - Must not be empty
        - Must start with sk-

        Raises:
            ValueError: If key is invalid
        """
        if not v or len(v.strip()) == 0:
            raise ValueError(
                "OPENAI_API_KEY is required. "
                "Get from: https://platform.openai.com/api-keys"
            )

        if not v.startswith("sk-"):
            raise ValueError(
                "OPENAI_API_KEY must start with sk- "
                "(OpenAI API key format)"
            )

        # Check for placeholder values
        if "your-openai-api-key" in v.lower():
            raise ValueError(
                "OPENAI_API_KEY contains placeholder value. "
                "Get actual key from: https://platform.openai.com/api-keys"
            )

        return v

    @property
    def allowed_origins(self) -> List[str]:
        """
        Returns list of allowed CORS origins based on environment.

        In development: allows localhost:3000
        In production: uses FRONTEND_URL from environment
        """
        origins = [self.FRONTEND_URL]

        # Add development origins if in dev mode
        if self.ENVIRONMENT == "development":
            dev_origins = [
                "http://localhost:3000",
                "http://127.0.0.1:3000",
            ]
            # Add unique origins only
            for origin in dev_origins:
                if origin not in origins:
                    origins.append(origin)

        return origins

    @property
    def is_production(self) -> bool:
        """Returns True if running in production environment."""
        return self.ENVIRONMENT == "production"

    @property
    def is_development(self) -> bool:
        """Returns True if running in development environment."""
        return self.ENVIRONMENT == "development"

    class Config:
        """Pydantic configuration."""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# Global settings instance
# This will be imported throughout the application
# Validation happens automatically when this is instantiated
settings = Settings()
