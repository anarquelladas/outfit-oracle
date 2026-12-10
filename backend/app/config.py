from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./outfit_oracle.db"
    secret_key: str = "dev-only-secret-change-me-in-production-0123456789"
    token_minutes: int = 60 * 24
    upload_dir: str = "uploads"
    ai_provider: str = "auto"  # auto | gemini | claude
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"  # los modelos cambian: ver la lista vigente en AI Studio
    anthropic_api_key: str = ""
    ai_model: str = "claude-sonnet-5-5"
    ai_daily_limit: int = 10
    demo_ai_daily_limit: int = 5
    demo_mode: bool = False  # activa el acceso con un clic (POST /api/auth/demo)
    cors_origins: str = "http://localhost:5173"


settings = Settings()
