from datetime import time
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class DayOfWeek(str, Enum):
    MONDAY = "MONDAY"
    TUESDAY = "TUESDAY"
    WEDNESDAY = "WEDNESDAY"
    THURSDAY = "THURSDAY"
    FRIDAY = "FRIDAY"


class TeacherCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    code: str = Field(..., min_length=1, max_length=20)
    max_hours_per_week: int = Field(default=40, ge=1, le=60)
    max_hours_per_day: int = Field(default=8, ge=1, le=12)


class TeacherResponse(BaseModel):
    id: int
    name: str
    code: str
    max_hours_per_week: int
    max_hours_per_day: int

    model_config = {"from_attributes": True}


class SubjectCreate(BaseModel):
    name: str
    code: str
    hours_per_week: int = Field(..., ge=1, le=40)
    requires_lab: bool = False


class SubjectResponse(BaseModel):
    id: int
    name: str
    code: str
    hours_per_week: int
    requires_lab: bool

    model_config = {"from_attributes": True}


class GroupCreate(BaseModel):
    name: str
    code: str
    size: int = Field(..., ge=1, le=100)
    year: int = Field(..., ge=1, le=6)


class GroupResponse(BaseModel):
    id: int
    name: str
    code: str
    size: int
    year: int

    model_config = {"from_attributes": True}


class RoomCreate(BaseModel):
    name: str
    code: str
    capacity: int = Field(..., ge=1, le=200)
    is_lab: bool = False


class RoomResponse(BaseModel):
    id: int
    name: str
    code: str
    capacity: int
    is_lab: bool

    model_config = {"from_attributes": True}


class TimeSlotCreate(BaseModel):
    day: DayOfWeek
    start_hour: int = Field(..., ge=0, le=23)
    start_minute: int = Field(..., ge=0, le=59)
    end_hour: int = Field(..., ge=0, le=23)
    end_minute: int = Field(..., ge=0, le=59)


class TimeSlotResponse(BaseModel):
    id: int
    day: DayOfWeek
    start_hour: int
    start_minute: int
    end_hour: int
    end_minute: int

    model_config = {"from_attributes": True}


class LessonCreate(BaseModel):
    subject_id: int
    teacher_id: int
    group_id: int
    hours_per_week: int = Field(..., ge=1, le=40)
    preferred_room_type: Optional[str] = None
    fixed_slot: Optional[int] = None


class LessonResponse(BaseModel):
    id: int
    subject_id: int
    teacher_id: int
    group_id: int
    hours_per_week: int
    preferred_room_type: Optional[str] = None
    fixed_slot: Optional[int] = None

    model_config = {"from_attributes": True}


class ConstraintCreate(BaseModel):
    type: str
    data: dict[str, Any]
    is_hard: bool = True
    weight: float = Field(default=1.0, ge=0.0, le=100.0)


class ConstraintResponse(BaseModel):
    id: int
    type: str
    data: dict[str, Any]
    is_hard: bool
    weight: float
    enabled: bool

    model_config = {"from_attributes": True}


class ConstraintExplanation(BaseModel):
    type: str
    data: dict[str, Any]
    is_hard: bool
    explanation: str


class ScheduledLessonResponse(BaseModel):
    lesson_id: int
    slot_index: int
    room_id: int
    subject_name: str = ""
    teacher_name: str = ""
    group_name: str = ""
    room_name: str = ""
    day: str = ""
    start_time: str = ""
    end_time: str = ""
    fixed: bool = False


class ScheduleResponse(BaseModel):
    id: int
    name: str
    score: float
    lessons: list[ScheduledLessonResponse]


class ScheduleGenerateRequest(BaseModel):
    name: str = Field(default="Horario")
    centre_id: Optional[int] = None


class NLConstraintRequest(BaseModel):
    text: str


class NLConstraintResponse(BaseModel):
    constraint: ConstraintCreate
    explanation: str


class ConflictExplanationRequest(BaseModel):
    schedule_id: int


class ConflictExplanationResponse(BaseModel):
    conflicts: list[str]
    suggestions: list[str]
