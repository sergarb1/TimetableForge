"""Phase 3 tables and columns

Revision ID: 0002
Revises: 0001
Create Date: 2026-05-29
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "centres",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("code", sa.String(20), unique=True, nullable=False),
        sa.Column("address", sa.String(300), nullable=True),
    )
    op.create_table(
        "schedule_assignments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("schedule_id", sa.Integer(), sa.ForeignKey("schedules.id"), nullable=False),
        sa.Column("lesson_id", sa.Integer(), sa.ForeignKey("lessons.id"), nullable=False),
        sa.Column("slot_index", sa.Integer(), nullable=False),
        sa.Column("room_id", sa.Integer(), sa.ForeignKey("rooms.id"), nullable=False),
        sa.Column("fixed", sa.Boolean(), default=False),
    )
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("username", sa.String(100), unique=True, nullable=False),
        sa.Column("email", sa.String(200), unique=True, nullable=False),
        sa.Column("hashed_password", sa.String(200), nullable=False),
        sa.Column("full_name", sa.String(200), default=""),
        sa.Column("disabled", sa.Boolean(), default=False),
        sa.Column("role", sa.String(20), default="user"),
    )

    op.add_column("teachers", sa.Column("centre_id", sa.Integer(), sa.ForeignKey("centres.id"), nullable=True))
    op.add_column("groups", sa.Column("centre_id", sa.Integer(), sa.ForeignKey("centres.id"), nullable=True))
    op.add_column("rooms", sa.Column("centre_id", sa.Integer(), sa.ForeignKey("centres.id"), nullable=True))
    op.add_column("schedules", sa.Column("centre_id", sa.Integer(), sa.ForeignKey("centres.id"), nullable=True))
    op.add_column("timeslots", sa.Column("slot_index", sa.Integer(), unique=True, nullable=True))

    op.execute("UPDATE timeslots SET slot_index = id")


def downgrade() -> None:
    op.drop_table("schedule_assignments")

    op.drop_column("teachers", "centre_id")
    op.drop_column("groups", "centre_id")
    op.drop_column("rooms", "centre_id")
    op.drop_column("schedules", "centre_id")
    op.drop_column("timeslots", "slot_index")

    op.drop_table("users")
    op.drop_table("centres")
