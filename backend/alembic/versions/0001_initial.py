"""Initial migration

Revision ID: 0001
Revises:
Create Date: 2026-05-29
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "teachers",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("code", sa.String(20), unique=True, nullable=False),
        sa.Column("max_hours_per_week", sa.Integer(), default=40),
        sa.Column("max_hours_per_day", sa.Integer(), default=8),
    )
    op.create_table(
        "subjects",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("code", sa.String(20), unique=True, nullable=False),
        sa.Column("hours_per_week", sa.Integer(), nullable=False),
        sa.Column("requires_lab", sa.Boolean(), default=False),
    )
    op.create_table(
        "groups",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("code", sa.String(20), unique=True, nullable=False),
        sa.Column("size", sa.Integer(), nullable=False),
        sa.Column("year", sa.Integer(), nullable=False),
    )
    op.create_table(
        "rooms",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("code", sa.String(20), unique=True, nullable=False),
        sa.Column("capacity", sa.Integer(), nullable=False),
        sa.Column("is_lab", sa.Boolean(), default=False),
    )
    op.create_table(
        "timeslots",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("day", sa.String(20), nullable=False),
        sa.Column("start_hour", sa.Integer(), nullable=False),
        sa.Column("start_minute", sa.Integer(), nullable=False),
        sa.Column("end_hour", sa.Integer(), nullable=False),
        sa.Column("end_minute", sa.Integer(), nullable=False),
    )
    op.create_table(
        "lessons",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("subject_id", sa.Integer(), sa.ForeignKey("subjects.id"), nullable=False),
        sa.Column("teacher_id", sa.Integer(), sa.ForeignKey("teachers.id"), nullable=False),
        sa.Column("group_id", sa.Integer(), sa.ForeignKey("groups.id"), nullable=False),
        sa.Column("hours_per_week", sa.Integer(), nullable=False),
        sa.Column("preferred_room_type", sa.String(50), nullable=True),
        sa.Column("fixed_slot", sa.Integer(), nullable=True),
    )
    op.create_table(
        "teacher_availabilities",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("teacher_id", sa.Integer(), sa.ForeignKey("teachers.id"), nullable=False),
        sa.Column("timeslot_id", sa.Integer(), sa.ForeignKey("timeslots.id"), nullable=False),
        sa.Column("available", sa.Boolean(), default=True),
    )
    op.create_table(
        "constraints",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("type", sa.String(100), nullable=False),
        sa.Column("data", sa.Text(), nullable=False),
        sa.Column("is_hard", sa.Boolean(), default=True),
        sa.Column("weight", sa.Float(), default=1.0),
        sa.Column("enabled", sa.Boolean(), default=True),
    )
    op.create_table(
        "schedules",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("score", sa.Float(), default=0.0),
        sa.Column("data", sa.Text(), default="{}"),
    )


def downgrade() -> None:
    op.drop_table("schedules")
    op.drop_table("constraints")
    op.drop_table("teacher_availabilities")
    op.drop_table("lessons")
    op.drop_table("timeslots")
    op.drop_table("rooms")
    op.drop_table("groups")
    op.drop_table("subjects")
    op.drop_table("teachers")
