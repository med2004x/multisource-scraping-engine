from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "multisource-scraping-engine"
    app_host: str = "0.0.0.0"
    app_port: int = 8082
    log_level: str = "INFO"
    source_config_path: str = "/service/src/config/sources.yml"
    default_rate_limit_delay_ms: int = 20

    model_config = SettingsConfigDict(env_file=".env.example", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
