from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Mosaic Manufacturing AI API"
    env: str = "dev"
    database_url: str = "postgresql+psycopg://mosaic:mosaic@localhost:5432/mosaic"
    redis_url: str = "redis://localhost:6379/0"
    openai_model_default: str = "gpt-4.1-mini"
    openai_model_reasoning: str = "gpt-4.1"
    openai_embedding_model: str = "text-embedding-3-small"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()

