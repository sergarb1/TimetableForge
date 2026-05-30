from app.constraints.base import Constraint, register_constraint
from app.constraints.hard_constraints import (
    TeacherAvailabilityConstraint,
    NoTeacherDuplicateConstraint,
    NoGroupDuplicateConstraint,
    NoRoomDuplicateConstraint,
    RoomCapacityConstraint,
)
from app.constraints.soft_constraints import (
    ConsecutiveBlockConstraint,
    DailyBalanceConstraint,
    MaxHoursConstraint,
    NoGapsConstraint,
    PreferredHoursConstraint,
)

__all__ = [
    "Constraint",
    "register_constraint",
    "TeacherAvailabilityConstraint",
    "NoTeacherDuplicateConstraint",
    "NoGroupDuplicateConstraint",
    "NoRoomDuplicateConstraint",
    "RoomCapacityConstraint",
    "MaxHoursConstraint",
    "ConsecutiveBlockConstraint",
    "NoGapsConstraint",
    "PreferredHoursConstraint",
    "DailyBalanceConstraint",
]
