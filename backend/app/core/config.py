from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    database_url: str = "sqlite:///./data/bite.db"
    media_directory: str = "./data/private_media"
    session_hours: int = Field(default=8, ge=1, le=24)
    together_gps_enabled: bool = True
    cors_origins: list[str] = ["http://localhost:8081", "http://127.0.0.1:8081"]


settings = Settings()
