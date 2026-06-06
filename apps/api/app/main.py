from fastapi import FastAPI

from app.brokers.ibkr.routes import router as ibkr_router
from app.core.config import get_settings
from app.domain.marketdata.routes import router as marketdata_router
from app.domain.portfolio.routes import router as portfolio_router
from app.domain.reports.routes import router as reports_router
from app.domain.risk.routes import router as risk_router
from app.health.routes import router as health_router


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name, version=settings.app_version)
    app.include_router(health_router)
    app.include_router(ibkr_router)
    app.include_router(portfolio_router)
    app.include_router(marketdata_router)
    app.include_router(risk_router)
    app.include_router(reports_router)
    return app


app = create_app()
