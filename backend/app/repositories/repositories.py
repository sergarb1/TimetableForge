import json
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.orm_models import (
    ConstraintModel,
    GroupModel,
    LessonModel,
    RoomModel,
    ScheduleModel,
    SubjectModel,
    TeacherAvailabilityModel,
    TeacherModel,
    TimeSlotModel,
)


class TeacherRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list(self) -> list[TeacherModel]:
        result = await self.session.execute(select(TeacherModel).order_by(TeacherModel.id))
        return list(result.scalars().all())

    async def get(self, teacher_id: int) -> Optional[TeacherModel]:
        return await self.session.get(TeacherModel, teacher_id)

    async def create(self, data: dict) -> TeacherModel:
        teacher = TeacherModel(**data)
        self.session.add(teacher)
        await self.session.flush()
        return teacher

    async def update(self, teacher_id: int, data: dict) -> Optional[TeacherModel]:
        teacher = await self.get(teacher_id)
        if not teacher:
            return None
        for key, value in data.items():
            setattr(teacher, key, value)
        await self.session.flush()
        return teacher

    async def delete(self, teacher_id: int) -> bool:
        teacher = await self.get(teacher_id)
        if not teacher:
            return False
        await self.session.delete(teacher)
        await self.session.flush()
        return True


class SubjectRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list(self) -> list[SubjectModel]:
        result = await self.session.execute(select(SubjectModel).order_by(SubjectModel.id))
        return list(result.scalars().all())

    async def get(self, subject_id: int) -> Optional[SubjectModel]:
        return await self.session.get(SubjectModel, subject_id)

    async def create(self, data: dict) -> SubjectModel:
        subject = SubjectModel(**data)
        self.session.add(subject)
        await self.session.flush()
        return subject

    async def update(self, subject_id: int, data: dict) -> Optional[SubjectModel]:
        subject = await self.get(subject_id)
        if not subject:
            return None
        for key, value in data.items():
            setattr(subject, key, value)
        await self.session.flush()
        return subject

    async def delete(self, subject_id: int) -> bool:
        subject = await self.get(subject_id)
        if not subject:
            return False
        await self.session.delete(subject)
        await self.session.flush()
        return True


class GroupRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list(self) -> list[GroupModel]:
        result = await self.session.execute(select(GroupModel).order_by(GroupModel.id))
        return list(result.scalars().all())

    async def get(self, group_id: int) -> Optional[GroupModel]:
        return await self.session.get(GroupModel, group_id)

    async def create(self, data: dict) -> GroupModel:
        group = GroupModel(**data)
        self.session.add(group)
        await self.session.flush()
        return group

    async def update(self, group_id: int, data: dict) -> Optional[GroupModel]:
        group = await self.get(group_id)
        if not group:
            return None
        for key, value in data.items():
            setattr(group, key, value)
        await self.session.flush()
        return group

    async def delete(self, group_id: int) -> bool:
        group = await self.get(group_id)
        if not group:
            return False
        await self.session.delete(group)
        await self.session.flush()
        return True


class RoomRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list(self) -> list[RoomModel]:
        result = await self.session.execute(select(RoomModel).order_by(RoomModel.id))
        return list(result.scalars().all())

    async def get(self, room_id: int) -> Optional[RoomModel]:
        return await self.session.get(RoomModel, room_id)

    async def create(self, data: dict) -> RoomModel:
        room = RoomModel(**data)
        self.session.add(room)
        await self.session.flush()
        return room

    async def update(self, room_id: int, data: dict) -> Optional[RoomModel]:
        room = await self.get(room_id)
        if not room:
            return None
        for key, value in data.items():
            setattr(room, key, value)
        await self.session.flush()
        return room

    async def delete(self, room_id: int) -> bool:
        room = await self.get(room_id)
        if not room:
            return False
        await self.session.delete(room)
        await self.session.flush()
        return True


class TimeSlotRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list(self) -> list[TimeSlotModel]:
        result = await self.session.execute(select(TimeSlotModel).order_by(TimeSlotModel.id))
        return list(result.scalars().all())

    async def get(self, timeslot_id: int) -> Optional[TimeSlotModel]:
        return await self.session.get(TimeSlotModel, timeslot_id)

    async def create(self, data: dict) -> TimeSlotModel:
        if "slot_index" not in data:
            result = await self.session.execute(select(TimeSlotModel).order_by(TimeSlotModel.id.desc()).limit(1))
            last = result.scalar_one_or_none()
            data["slot_index"] = (last.id + 1) if last else 1
        ts = TimeSlotModel(**data)
        self.session.add(ts)
        await self.session.flush()
        ts.slot_index = ts.slot_index or ts.id
        return ts

    async def delete(self, timeslot_id: int) -> bool:
        ts = await self.get(timeslot_id)
        if not ts:
            return False
        await self.session.delete(ts)
        await self.session.flush()
        return True


class LessonRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list(self) -> list[LessonModel]:
        result = await self.session.execute(
            select(LessonModel)
            .options(selectinload(LessonModel.subject), selectinload(LessonModel.teacher), selectinload(LessonModel.group))
            .order_by(LessonModel.id)
        )
        return list(result.scalars().all())

    async def get(self, lesson_id: int) -> Optional[LessonModel]:
        return await self.session.get(LessonModel, lesson_id)

    async def create(self, data: dict) -> LessonModel:
        lesson = LessonModel(**data)
        self.session.add(lesson)
        await self.session.flush()
        return lesson

    async def update(self, lesson_id: int, data: dict) -> Optional[LessonModel]:
        lesson = await self.get(lesson_id)
        if not lesson:
            return None
        for key, value in data.items():
            setattr(lesson, key, value)
        await self.session.flush()
        return lesson

    async def delete(self, lesson_id: int) -> bool:
        lesson = await self.get(lesson_id)
        if not lesson:
            return False
        await self.session.delete(lesson)
        await self.session.flush()
        return True


class ConstraintRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list(self) -> list[ConstraintModel]:
        result = await self.session.execute(select(ConstraintModel).order_by(ConstraintModel.id))
        return list(result.scalars().all())

    async def get(self, constraint_id: int) -> Optional[ConstraintModel]:
        return await self.session.get(ConstraintModel, constraint_id)

    async def create(self, data: dict) -> ConstraintModel:
        raw_data = data.get("data", {})
        if isinstance(raw_data, dict):
            raw_data = json.dumps(raw_data)
        constraint = ConstraintModel(
            type=data["type"],
            data=raw_data,
            is_hard=data.get("is_hard", True),
            weight=data.get("weight", 1.0),
        )
        self.session.add(constraint)
        await self.session.flush()
        return constraint

    async def update(self, constraint_id: int, data: dict) -> Optional[ConstraintModel]:
        constraint = await self.get(constraint_id)
        if not constraint:
            return None
        if "data" in data and isinstance(data["data"], dict):
            data["data"] = json.dumps(data["data"])
        for key, value in data.items():
            setattr(constraint, key, value)
        await self.session.flush()
        return constraint

    async def delete(self, constraint_id: int) -> bool:
        constraint = await self.get(constraint_id)
        if not constraint:
            return False
        await self.session.delete(constraint)
        await self.session.flush()
        return True


class ScheduleRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list(self) -> list[ScheduleModel]:
        result = await self.session.execute(select(ScheduleModel).order_by(ScheduleModel.id))
        return list(result.scalars().all())

    async def get(self, schedule_id: int) -> Optional[ScheduleModel]:
        return await self.session.get(ScheduleModel, schedule_id)

    async def create(self, data: dict) -> ScheduleModel:
        schedule = ScheduleModel(
            name=data["name"],
            score=data.get("score", 0.0),
            data=json.dumps(data.get("lessons", [])),
        )
        self.session.add(schedule)
        await self.session.flush()
        return schedule

    async def delete(self, schedule_id: int) -> bool:
        schedule = await self.get(schedule_id)
        if not schedule:
            return False
        await self.session.delete(schedule)
        await self.session.flush()
        return True
