from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"

class Settings(BaseSettings):
    mongodb_uri: str
    db_name: str = "resource_radar"
    OPENAI_API_KEY: str
    GEMINI_API_KEY: str

    model_config = SettingsConfigDict(env_file=ENV_FILE, env_prefix="", populate_by_name=True, extra="ignore")

settings = Settings()