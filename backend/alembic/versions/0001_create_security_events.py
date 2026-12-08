"""create security_events table

Revision ID: 0001
Revises:
Create Date: 2026-08-05

"""
from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "security_events",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("agent", sa.String(length=32), nullable=True),
        sa.Column("event_type", sa.String(length=32), nullable=True),
        sa.Column("source_name", sa.String(length=255), nullable=True),
        sa.Column("input_type", sa.String(length=32), nullable=True),
        sa.Column("input_preview", sa.Text(), nullable=True),
        sa.Column("user_query", sa.Text(), nullable=True),
        sa.Column("response_preview", sa.Text(), nullable=True),
        sa.Column("decision", sa.String(length=16), nullable=True),
        sa.Column("risk_score", sa.Integer(), nullable=True),
        sa.Column("risk_level", sa.String(length=16), nullable=True),
        sa.Column("judge_escalated", sa.Boolean(), nullable=True),
        sa.Column("llm_status", sa.String(length=16), nullable=True),
        sa.Column("attack_categories", sa.JSON(), nullable=True),
        sa.Column("qr_detected", sa.Boolean(), nullable=True),
        sa.Column("full_report", sa.JSON(), nullable=True),
    )
    op.create_index(
        "ix_security_events_id", "security_events", ["id"]
    )
    op.create_index(
        "ix_security_events_created_at", "security_events", ["created_at"]
    )
    op.create_index(
        "ix_security_events_agent", "security_events", ["agent"]
    )
    op.create_index(
        "ix_security_events_decision", "security_events", ["decision"]
    )
    op.create_index(
        "ix_security_events_event_type", "security_events", ["event_type"]
    )


def downgrade() -> None:
    op.drop_index(
        "ix_security_events_event_type", table_name="security_events"
    )
    op.drop_index(
        "ix_security_events_decision", table_name="security_events"
    )
    op.drop_index(
        "ix_security_events_agent", table_name="security_events"
    )
    op.drop_index(
        "ix_security_events_created_at", table_name="security_events"
    )
    op.drop_index(
        "ix_security_events_id", table_name="security_events"
    )
    op.drop_table("security_events")
