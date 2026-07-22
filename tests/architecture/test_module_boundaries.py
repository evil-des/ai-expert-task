from pathlib import Path

ROOT = Path(__file__).parents[2]


def test_funnel_owns_registration_and_delivery_layers() -> None:
    required = [
        "models.py",
        "repositories/funnel.py",
        "services/registration.py",
        "services/delivery.py",
        "dependencies/repositories.py",
        "dependencies/services.py",
        "telegram/router.py",
    ]
    assert all((ROOT / "app" / "funnel" / path).is_file() for path in required)


def test_dashboard_is_a_separate_read_module() -> None:
    required = [
        "repositories/dashboard.py",
        "services/dashboard.py",
        "dependencies.py",
        "routers.py",
        "routes/v1/dashboard.py",
        "presentation/templates/dashboard.html",
    ]
    assert all((ROOT / "app" / "dashboard" / path).is_file() for path in required)
