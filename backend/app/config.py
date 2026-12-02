from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/archive_ai"
    OPENAI_API_KEY: str | None = None
    OPEN_ROUTER_API_KEY: str | None = None
    FRONTEND_URL: str = "http://localhost:3000"
    OBSIDIAN_VAULT_PATH: str | None = None

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
