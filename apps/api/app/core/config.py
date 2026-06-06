from dataclasses import dataclass
from functools import lru_cache
from os import getenv


@dataclass(frozen=True)
class Settings:
    app_name: str = "IBKR Dashboard API"
    app_version: str = "0.1.0"
    database_url: str = "postgresql+asyncpg://ibkr:ibkr@localhost:5432/ibkr_dashboard"
    ibkr_gateway_url: str = "https://localhost:5000/v1/api"


@lru_cache
def get_settings() -> Settings:
    return Settings(
        app_name=getenv("APP_NAME", Settings.app_name),
        app_version=getenv("APP_VERSION", Settings.app_version),
        database_url=getenv("DATABASE_URL", Settings.database_url),
        ibkr_gateway_url=getenv("IBKR_GATEWAY_URL", Settings.ibkr_gateway_url).rstrip("/"),
    )
