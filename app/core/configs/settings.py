from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    bot_token: str
    admin_ids_raw: str = Field(default="", validation_alias="ADMIN_IDS")
    database_url: str = "postgresql+asyncpg://funnel:funnel@db:5432/funnel"
    redis_url: str = "redis://redis:6379/0"
    funnel_config_path: str = "app/funnel/configs/funnel.yaml"
    webapp_url: str = ""

    @property
    def admin_ids(self) -> set[int]:
        return {int(item.strip()) for item in self.admin_ids_raw.split(",") if item.strip()}


@lru_cache
def get_settings() -> Settings:
    return Settings()
