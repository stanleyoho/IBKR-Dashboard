from datetime import UTC, timedelta

from sqlalchemy import UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB

from app.db import models as portfolio_models  # noqa: F401
from app.db.base import Base
from app.domain.portfolio.models import utc_now


def test_portfolio_models_register_expected_tables() -> None:
    expected_tables = {
        "broker_accounts",
        "balance_snapshots",
        "positions",
        "option_contracts",
        "sync_jobs",
    }

    assert expected_tables.issubset(Base.metadata.tables)


def test_portfolio_models_define_expected_constraints_and_columns() -> None:
    broker_accounts = Base.metadata.tables["broker_accounts"]
    positions = Base.metadata.tables["positions"]
    balance_snapshots = Base.metadata.tables["balance_snapshots"]
    sync_jobs = Base.metadata.tables["sync_jobs"]

    broker_account_unique_constraints = {
        constraint.name
        for constraint in broker_accounts.constraints
        if isinstance(constraint, UniqueConstraint)
    }
    position_unique_constraints = {
        constraint.name
        for constraint in positions.constraints
        if isinstance(constraint, UniqueConstraint)
    }

    assert "uq_broker_accounts_broker_account_id" in broker_account_unique_constraints
    assert "uq_positions_account_symbol_asset_class" in position_unique_constraints
    assert broker_accounts.c.display_name.nullable is False
    assert isinstance(balance_snapshots.c.raw_payload.type, JSONB)
    assert sync_jobs.c.metadata.name == "metadata"


def test_utc_now_returns_timezone_aware_datetime() -> None:
    current_time = utc_now()

    assert current_time.tzinfo is UTC
    assert current_time.utcoffset() == timedelta(0)
