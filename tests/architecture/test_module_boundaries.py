from pathlib import Path

ROOT = Path(__file__).parents[2]


def test_funnel_owns_required_modular_monolith_layers() -> None:
    required = [
        "models.py",
        "routers.py",
        "repositories/funnel.py",
        "services/funnel.py",
        "dependencies/repositories.py",
        "dependencies/services.py",
        "routes/v1/dashboard.py",
        "telegram/router.py",
    ]
    assert all((ROOT / "app" / "funnel" / path).is_file() for path in required)
