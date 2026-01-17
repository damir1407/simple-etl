"""Init schema (brands, sync_runs, conflict_logs)

Revision ID: 0001_init_schema
Revises:
Create Date: 2026-01-16

"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "0001_init_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "brands",
        sa.Column("id", sa.Text(), primary_key=True),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("ad_count", sa.Integer(), nullable=True),
        sa.Column("last_seen", sa.Date(), nullable=True),
        sa.Column("country_code", sa.Text(), nullable=True),
        sa.Column("source", sa.Text(), nullable=False),
        sa.Column("data_hash", sa.Text(), nullable=False, server_default=sa.text("''")),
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
    )
    op.create_index("idx_brands_country_code", "brands", ["country_code"])
    op.create_index("idx_brands_ad_count", "brands", ["ad_count"])
    op.create_index("idx_brands_last_seen", "brands", ["last_seen"])
    op.create_index("idx_brands_data_hash", "brands", ["data_hash"])

    op.create_table(
        "sync_runs",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("status", sa.Text(), nullable=False, server_default=sa.text("'completed'")),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("sources_processed", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("files_skipped", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("records_ingested", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("records_after_dedup", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("duplicates_merged", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("inserted", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("updated", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("unchanged", sa.Integer(), nullable=False, server_default=sa.text("0")),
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
    )
    op.create_index("idx_sync_runs_started_at", "sync_runs", ["started_at"])

    op.create_table(
        "conflict_logs",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("sync_run_id", sa.Integer(), nullable=False),
        sa.Column("brand_id", sa.Text(), nullable=False),
        sa.Column("sources", sa.Text(), nullable=False),
        sa.Column("details", sa.JSON(), nullable=False),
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
        sa.ForeignKeyConstraint(["sync_run_id"], ["sync_runs.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["brand_id"], ["brands.id"], ondelete="CASCADE"),
    )
    op.create_index("idx_conflict_logs_sync_run_id", "conflict_logs", ["sync_run_id"])
    op.create_index("idx_conflict_logs_brand_id", "conflict_logs", ["brand_id"])


def downgrade() -> None:
    op.drop_index("idx_conflict_logs_brand_id", table_name="conflict_logs")
    op.drop_index("idx_conflict_logs_sync_run_id", table_name="conflict_logs")
    op.drop_table("conflict_logs")

    op.drop_index("idx_sync_runs_started_at", table_name="sync_runs")
    op.drop_table("sync_runs")

    op.drop_index("idx_brands_data_hash", table_name="brands")
    op.drop_index("idx_brands_last_seen", table_name="brands")
    op.drop_index("idx_brands_ad_count", table_name="brands")
    op.drop_index("idx_brands_country_code", table_name="brands")
    op.drop_table("brands")

