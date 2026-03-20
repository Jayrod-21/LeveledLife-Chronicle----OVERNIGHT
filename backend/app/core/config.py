# LeveledLife Chronicle — Application Configuration
# Version: v0.2.0
#
# Loads all environment variables into a typed settings object.
# Uses pydantic-settings for validation and .env file support.

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.

    Attributes:
        database_url: Full PostgreSQL connection string.
        environment: "development" or "production".
        debug: Enable debug logging and auto-reload.
        jwt_secret_key: Secret for signing JWT tokens (future use).
        jwt_algorithm: Algorithm used by JWT encoder.
        jwt_access_token_expire_minutes: Token lifetime in minutes.
        openai_api_key: API key for Whisper transcription.
        anthropic_api_key: API key for Claude Sonnet analysis.
        claude_model: Claude model ID for in-app AI calls.
        default_user_id: UUID of the default single user (v1).
        default_user_display_name: Display name for the default user.
    """

    # Database
    database_url: str = "postgresql://llc_user:change_me@db:5432/leveledlife"

    # App environment
    environment: str = "development"
    debug: bool = True

    # JWT Auth (disabled in v1 single-user mode, but config is ready)
    jwt_secret_key: str = "change_me_to_a_random_secret_key"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 1440

    # External API keys
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    claude_model: str = "claude-sonnet-4-6-20250514"

    # Default single user for v1
    default_user_id: str = "00000000-0000-4000-a000-000000000001"
    default_user_display_name: str = "Player One"

    class Config:
        # Tell pydantic-settings to read from .env files
        env_file = ".env"
        extra = "ignore"


# Singleton settings instance — import this everywhere
settings = Settings()
