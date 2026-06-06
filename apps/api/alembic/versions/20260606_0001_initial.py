"""initial

Revision ID: 20260606_0001
Revises:
Create Date: 2026-06-06
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "20260606_0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "broker_accounts",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("broker", sa.String(length=32), nullable=False),
        sa.Column("account_id", sa.String(length=64), nullable=False),
        sa.Column(
            "display_name",
            sa.String(length=255),
            nullable=False,
            server_default=sa.text("''"),
        ),
        sa.Column("base_currency", sa.String(length=8), nullable=False),
        sa.Column(
            "auth_status",
            sa.String(length=32),
            nullable=False,
            server_default=sa.text("'unknown'"),
        ),
        sa.Column("last_synced_at", sa.DateTime(timezone=True), nullable=True),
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
        sa.UniqueConstraint("broker", "account_id", name="uq_broker_accounts_broker_account_id"),
    )

    op.create_table(
        "balance_snapshots",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column(
            "broker_account_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("broker_accounts.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("net_liquidation", sa.Numeric(20, 2), nullable=False),
        sa.Column("cash", sa.Numeric(20, 2), nullable=False),
        sa.Column("buying_power", sa.Numeric(20, 2), nullable=False),
        sa.Column("currency", sa.String(length=8), nullable=False),
        sa.Column("snapshot_at", sa.DateTime(timezone=True), nullable=False),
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
    )
    op.create_index(
        "ix_balance_snapshots_broker_account_snapshot_at",
        "balance_snapshots",
        ["broker_account_id", "snapshot_at"],
    )

    op.create_table(
        "positions",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column(
            "broker_account_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("broker_accounts.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("symbol", sa.String(length=32), nullable=False),
        sa.Column("asset_class", sa.String(length=32), nullable=False),
        sa.Column("quantity", sa.Numeric(24, 8), nullable=False),
        sa.Column("market_value", sa.Numeric(20, 2), nullable=False),
        sa.Column("average_cost", sa.Numeric(20, 6), nullable=False),
        sa.Column("cost_basis", sa.Numeric(20, 2), nullable=False),
        sa.Column("unrealized_pnl", sa.Numeric(20, 2), nullable=False),
        sa.Column("currency", sa.String(length=8), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "raw_payload",
            sa.dialects.postgresql.JSONB(),
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
        ),
        sa.UniqueConstraint(
            "broker_account_id",
            "symbol",
            "asset_class",
            name="uq_positions_account_symbol_asset_class",
        ),
    )
    op.create_index("ix_positions_broker_account_id", "positions", ["broker_account_id"])

    op.create_table(
        "option_contracts",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column(
            "position_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("positions.id", ondelete="CASCADE"),
            nullable=False,
            unique=True,
        ),
        sa.Column("underlying_symbol", sa.String(length=32), nullable=False),
        sa.Column("expiration_date", sa.Date(), nullable=False),
        sa.Column("strike", sa.Numeric(20, 6), nullable=False),
        sa.Column("right", sa.String(length=8), nullable=False),
        sa.Column("multiplier", sa.Integer(), nullable=False, server_default=sa.text("100")),
    )

    op.create_table(
        "sync_jobs",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("broker", sa.String(length=32), nullable=False),
        sa.Column("trigger_source", sa.String(length=32), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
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
    op.create_index("ix_sync_jobs_broker_started_at", "sync_jobs", ["broker", "started_at"])


def downgrade() -> None:
    op.drop_index("ix_sync_jobs_broker_started_at", table_name="sync_jobs")
    op.drop_table("sync_jobs")
    op.drop_table("option_contracts")
    op.drop_index("ix_positions_broker_account_id", table_name="positions")
    op.drop_table("positions")
    op.drop_index("ix_balance_snapshots_broker_account_snapshot_at", table_name="balance_snapshots")
    op.drop_table("balance_snapshots")
    op.drop_table("broker_accounts")
