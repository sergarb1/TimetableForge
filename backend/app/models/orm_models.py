from datetime import time

from sqlalchemy import Boolean, Enum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class CentreModel(Base):
    __tablename__ = "centres"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    code: Mapped[str] = mapped_column(String(20), unique=True)
    address: Mapped[str | None] = mapped_column(String(300), nullable=True)

    teachers = relationship("TeacherModel", back_populates="centre")
    groups = relationship("GroupModel", back_populates="centre")
    rooms = relationship("RoomModel", back_populates="centre")


class TeacherModel(Base):
    __tablename__ = "teachers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    code: Mapped[str] = mapped_column(String(20), unique=True)
    max_hours_per_week: Mapped[int] = mapped_column(Integer, default=40)
    max_hours_per_day: Mapped[int] = mapped_column(Integer, default=8)
    centre_id: Mapped[int | None] = mapped_column(ForeignKey("centres.id"), nullable=True)

    centre = relationship("CentreModel", back_populates="teachers")
    lessons = relationship("LessonModel", back_populates="teacher")
    availabilities = relationship("TeacherAvailabilityModel", back_populates="teacher")


class SubjectModel(Base):
    __tablename__ = "subjects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    code: Mapped[str] = mapped_column(String(20), unique=True)
    hours_per_week: Mapped[int] = mapped_column(Integer)
    requires_lab: Mapped[bool] = mapped_column(Boolean, default=False)

    lessons = relationship("LessonModel", back_populates="subject")


class GroupModel(Base):
    __tablename__ = "groups"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    code: Mapped[str] = mapped_column(String(20), unique=True)
    size: Mapped[int] = mapped_column(Integer)
    year: Mapped[int] = mapped_column(Integer)
    centre_id: Mapped[int | None] = mapped_column(ForeignKey("centres.id"), nullable=True)

    centre = relationship("CentreModel", back_populates="groups")
    lessons = relationship("LessonModel", back_populates="group")


class RoomModel(Base):
    __tablename__ = "rooms"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    code: Mapped[str] = mapped_column(String(20), unique=True)
    capacity: Mapped[int] = mapped_column(Integer)
    is_lab: Mapped[bool] = mapped_column(Boolean, default=False)
    centre_id: Mapped[int | None] = mapped_column(ForeignKey("centres.id"), nullable=True)

    centre = relationship("CentreModel", back_populates="rooms")


class TimeSlotModel(Base):
    __tablename__ = "timeslots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    slot_index: Mapped[int] = mapped_column(Integer, unique=True)
    day: Mapped[str] = mapped_column(String(20))
    start_hour: Mapped[int] = mapped_column(Integer)
    start_minute: Mapped[int] = mapped_column(Integer)
    end_hour: Mapped[int] = mapped_column(Integer)
    end_minute: Mapped[int] = mapped_column(Integer)


class LessonModel(Base):
    __tablename__ = "lessons"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"))
    teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id"))
    group_id: Mapped[int] = mapped_column(ForeignKey("groups.id"))
    hours_per_week: Mapped[int] = mapped_column(Integer)
    preferred_room_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    fixed_slot: Mapped[int | None] = mapped_column(Integer, nullable=True)

    subject = relationship("SubjectModel", back_populates="lessons")
    teacher = relationship("TeacherModel", back_populates="lessons")
    group = relationship("GroupModel", back_populates="lessons")


class TeacherAvailabilityModel(Base):
    __tablename__ = "teacher_availabilities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id"))
    timeslot_id: Mapped[int] = mapped_column(ForeignKey("timeslots.id"))
    available: Mapped[bool] = mapped_column(Boolean, default=True)

    teacher = relationship("TeacherModel", back_populates="availabilities")


class ConstraintModel(Base):
    __tablename__ = "constraints"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    type: Mapped[str] = mapped_column(String(100))
    data: Mapped[str] = mapped_column(Text)
    is_hard: Mapped[bool] = mapped_column(Boolean, default=True)
    weight: Mapped[float] = mapped_column(Float, default=1.0)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)


class ScheduleModel(Base):
    __tablename__ = "schedules"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    score: Mapped[float] = mapped_column(Float, default=0.0)
    centre_id: Mapped[int | None] = mapped_column(ForeignKey("centres.id"), nullable=True)
    data: Mapped[str] = mapped_column(Text, default="{}")

    assignments = relationship("ScheduleAssignmentModel", back_populates="schedule", cascade="all, delete-orphan")


class ScheduleAssignmentModel(Base):
    __tablename__ = "schedule_assignments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    schedule_id: Mapped[int] = mapped_column(ForeignKey("schedules.id"))
    lesson_id: Mapped[int] = mapped_column(ForeignKey("lessons.id"))
    slot_index: Mapped[int] = mapped_column(Integer)
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id"))
    fixed: Mapped[bool] = mapped_column(Boolean, default=False)

    schedule = relationship("ScheduleModel", back_populates="assignments")
    lesson = relationship("LessonModel")
    room = relationship("RoomModel")


class UserModel(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(100), unique=True)
    email: Mapped[str] = mapped_column(String(200), unique=True)
    hashed_password: Mapped[str] = mapped_column(String(200))
    full_name: Mapped[str] = mapped_column(String(200), default="")
    disabled: Mapped[bool] = mapped_column(Boolean, default=False)
    role: Mapped[str] = mapped_column(String(20), default="user")
