from app.core.configs.settings import get_settings
from app.funnel.config import FunnelConfig, get_funnel_config


def test_funnel_config_preserves_two_ordered_follow_ups() -> None:
    config = FunnelConfig.model_validate(
        {
            "messages": {
                "welcome": "Hello",
                "request_phone": "Phone",
                "follow_ups": [
                    {"delay_seconds": 10, "text": "First"},
                    {"delay_seconds": 60, "text": "Second"},
                ],
            }
        }
    )
    assert [item.delay_seconds for item in config.messages.follow_ups] == [10, 60]


def test_default_funnel_yaml_is_owned_by_funnel_module(monkeypatch) -> None:
    monkeypatch.setenv("BOT_TOKEN", "test")
    monkeypatch.delenv("FUNNEL_CONFIG_PATH", raising=False)
    get_settings.cache_clear()
    get_funnel_config.cache_clear()

    config = get_funnel_config()

    assert config.messages.follow_ups[0].delay_seconds == 10
