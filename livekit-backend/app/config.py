from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    database_url: str
    livekit_url: str
    livekit_api_key: str
    livekit_api_secret: str
    agent_api_key: str
    cors_origins: str


settings = Settings()  # type: ignore[call-arg]  # values come from .env
