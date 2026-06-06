from app.core.config import get_settings


def test_default_database_url_targets_postgres() -> None:
    get_settings.cache_clear()

    settings = get_settings()

    assert settings.database_url.startswith("postgresql+asyncpg://")
