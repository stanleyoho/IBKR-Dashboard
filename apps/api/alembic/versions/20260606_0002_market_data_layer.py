"""market data layer

Revision ID: 20260606_0002
Revises: 20260606_0001
Create Date: 2026-06-06
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "20260606_0002"
down_revision: str | None = "20260606_0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "watchlist_symbols",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("symbol", sa.String(length=32), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False, server_default=sa.text("''")),
        sa.Column("asset_class", sa.String(length=32), nullable=False),
        sa.Column("exchange", sa.String(length=32), nullable=False, server_default=sa.text("''")),
        sa.Column("currency", sa.String(length=8), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column(
            "tags",
            sa.dialects.postgresql.JSONB(),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.UniqueConstraint(
            "symbol",
            "asset_class",
            name="uq_watchlist_symbols_symbol_asset_class",
        ),
    )

    op.create_table(
        "market_bars",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("symbol", sa.String(length=32), nullable=False),
        sa.Column("asset_class", sa.String(length=32), nullable=False),
        sa.Column("timeframe", sa.String(length=16), nullable=False),
        sa.Column("session", sa.String(length=32), nullable=False),
        sa.Column("bar_date", sa.Date(), nullable=False),
        sa.Column("open", sa.Numeric(20, 6), nullable=False),
        sa.Column("high", sa.Numeric(20, 6), nullable=False),
        sa.Column("low", sa.Numeric(20, 6), nullable=False),
        sa.Column("close", sa.Numeric(20, 6), nullable=False),
        sa.Column("volume", sa.Numeric(24, 2), nullable=False),
        sa.Column("vwap", sa.Numeric(20, 6), nullable=True),
        sa.Column("provider", sa.String(length=32), nullable=False),
        sa.Column("provider_timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column("is_adjusted", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column(
            "raw_payload",
            sa.dialects.postgresql.JSONB(),
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.UniqueConstraint(
            "symbol",
            "asset_class",
            "timeframe",
            "session",
            "bar_date",
            "provider",
            name="uq_market_bars_identity",
        ),
    )
    op.create_index(
        "ix_market_bars_symbol_timeframe_bar_date",
        "market_bars",
        ["symbol", "timeframe", "bar_date"],
    )
    op.create_index(
        "ix_market_bars_provider_timestamp",
        "market_bars",
        ["provider", "provider_timestamp"],
    )

    op.create_table(
        "technical_indicators",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("symbol", sa.String(length=32), nullable=False),
        sa.Column("asset_class", sa.String(length=32), nullable=False),
        sa.Column("timeframe", sa.String(length=16), nullable=False),
        sa.Column("bar_date", sa.Date(), nullable=False),
        sa.Column("ma5", sa.Numeric(20, 6), nullable=True),
        sa.Column("ma10", sa.Numeric(20, 6), nullable=True),
        sa.Column("ma20", sa.Numeric(20, 6), nullable=True),
        sa.Column("ma60", sa.Numeric(20, 6), nullable=True),
        sa.Column("atr14", sa.Numeric(20, 6), nullable=True),
        sa.Column("source_bar_count", sa.Integer(), nullable=False),
        sa.Column(
            "computed_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.UniqueConstraint(
            "symbol",
            "asset_class",
            "timeframe",
            "bar_date",
            name="uq_technical_indicators_identity",
        ),
    )
    op.create_index(
        "ix_technical_indicators_symbol_timeframe_bar_date",
        "technical_indicators",
        ["symbol", "timeframe", "bar_date"],
    )

    op.create_table(
        "market_data_jobs",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("provider", sa.String(length=32), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("symbol_count", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("bar_count", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column(
            "started_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column(
            "metadata",
            sa.dialects.postgresql.JSONB(),
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
        ),
    )
    op.create_index(
        "ix_market_data_jobs_provider_started_at",
        "market_data_jobs",
        ["provider", "started_at"],
    )


def downgrade() -> None:
    op.drop_index("ix_market_data_jobs_provider_started_at", table_name="market_data_jobs")
    op.drop_table("market_data_jobs")
    op.drop_index(
        "ix_technical_indicators_symbol_timeframe_bar_date",
        table_name="technical_indicators",
    )
    op.drop_table("technical_indicators")
    op.drop_index("ix_market_bars_provider_timestamp", table_name="market_bars")
    op.drop_index("ix_market_bars_symbol_timeframe_bar_date", table_name="market_bars")
    op.drop_table("market_bars")
    op.drop_table("watchlist_symbols")
