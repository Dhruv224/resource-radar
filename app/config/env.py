from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    mongodb_uri: str
    db_name: str = "resource_radar"

    model_config = SettingsConfigDict(env_file=".env", env_prefix="", populate_by_name=True)

settings = Settings()