from app.core.configs.settings import get_settings


def test_funnel_router_is_module_level_adapter(monkeypatch) -> None:
    monkeypatch.setenv("BOT_TOKEN", "test")
    get_settings.cache_clear()
    from app.funnel.telegram.router import router

    assert router.name == "funnel"
    assert len(router.message.handlers) == 3
