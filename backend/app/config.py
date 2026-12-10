from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./outfit_oracle.db"
    secret_key: str = "dev-only-secret-change-me-in-production-0123456789"
    token_minutes: int = 60 * 24
    upload_dir: str = "uploads"
    anthropic_api_key: str = ""
    ai_model: str = "claude-sonnet-5-5"
    cors_origins: str = "http://localhost:5173"


settings = Settings()
