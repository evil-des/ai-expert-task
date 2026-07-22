from fastapi.testclient import TestClient

from app.core.configs.settings import get_settings


def test_health_and_modular_dashboard_route_are_registered(monkeypatch) -> None:
    monkeypatch.setenv("BOT_TOKEN", "test")
    monkeypatch.setenv("ADMIN_IDS", "1")
    get_settings.cache_clear()
    from app.main import app

    with TestClient(app) as client:
        assert client.get("/health").json() == {"status": "ok"}
        assert "Статистика бота" in client.get("/").text
        assert "/api/v1/dashboard" in app.openapi()["paths"]
