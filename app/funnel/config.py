from functools import lru_cache
from pathlib import Path

import yaml
from pydantic import BaseModel, Field

from app.core.configs.settings import get_settings


class FollowUpConfig(BaseModel):
    delay_seconds: int = Field(gt=0)
    text: str = Field(min_length=1)


class MessagesConfig(BaseModel):
    welcome: str
    request_phone: str
    follow_ups: list[FollowUpConfig] = Field(min_length=2, max_length=2)


class FunnelConfig(BaseModel):
    messages: MessagesConfig


@lru_cache
def get_funnel_config(path: str | None = None) -> FunnelConfig:
    config_path = Path(path or get_settings().funnel_config_path)
    with config_path.open(encoding="utf-8") as source:
        return FunnelConfig.model_validate(yaml.safe_load(source))
