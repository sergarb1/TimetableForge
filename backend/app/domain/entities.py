from dataclasses import dataclass
from enum import Enum
from typing import Optional


class DayOfWeek(Enum):
    MONDAY = 1
    TUESDAY = 2
    WEDNESDAY = 3
    THURSDAY = 4
    FRIDAY = 5


@dataclass
class TimeSlot:
    id: int
    day: DayOfWeek
    start_hour: int
    start_minute: int
    end_hour: int
    end_minute: int
    slot_index: int = 0

    @property
    def label(self) -> str:
        return f"{self.day.name} {self.start_hour:02d}:{self.start_minute:02d}-{self.end_hour:02d}:{self.end_minute:02d}"


@dataclass
class Teacher:
    id: int
    name: str
    code: str
    max_hours_per_week: int
    max_hours_per_day: int


@dataclass
class Subject:
    id: int
    name: str
    code: str
    hours_per_week: int
    requires_lab: bool = False


@dataclass
class Group:
    id: int
    name: str
    code: str
    size: int
    year: int


@dataclass
class Room:
    id: int
    name: str
    code: str
    capacity: int
    is_lab: bool = False


@dataclass
class Lesson:
    id: int
    subject: Subject
    teacher: Teacher
    group: Group
    hours_per_week: int
    preferred_room_type: Optional[str] = None
    fixed_slot: Optional[int] = None


@dataclass
class Schedule:
    id: int
    name: str
    lessons: list["ScheduledLesson"]
    score: float = 0.0


@dataclass
class ScheduledLesson:
    lesson_id: int
    slot_index: int
    room_id: int
