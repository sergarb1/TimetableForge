import json
import logging
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.constraints.base import create_constraint, get_constraint_class
from app.domain.entities import Group, Lesson, Room, Subject, Teacher, TimeSlot
from app.domain.entities import DayOfWeek as DomainDayOfWeek
from app.models.orm_models import (
    ConstraintModel,
    GroupModel,
    LessonModel,
    RoomModel,
    ScheduleAssignmentModel,
    ScheduleModel,
    SubjectModel,
    TeacherModel,
    TimeSlotModel,
)
from app.repositories.repositories import (
    ConstraintRepository,
    GroupRepository,
    LessonRepository,
    RoomRepository,
    ScheduleRepository,
    SubjectRepository,
    TeacherRepository,
    TimeSlotRepository,
)
from app.solver.solver import ScheduleSolver, SolverConfig

logger = logging.getLogger(__name__)


def _day_from_str(day_str: str) -> DomainDayOfWeek:
    for d in DomainDayOfWeek:
        if d.name == day_str:
            return d
    return DomainDayOfWeek.MONDAY


async def build_solver_from_db(
    session: AsyncSession,
    fixed_assignments: Optional[list[dict]] = None,
    centre_id: Optional[int] = None,
) -> ScheduleSolver:
    teacher_repo = TeacherRepository(session)
    subject_repo = SubjectRepository(session)
    group_repo = GroupRepository(session)
    room_repo = RoomRepository(session)
    timeslot_repo = TimeSlotRepository(session)
    lesson_repo = LessonRepository(session)
    constraint_repo = ConstraintRepository(session)

    teacher_models = await teacher_repo.list()
    subject_models = await subject_repo.list()
    group_models = await group_repo.list()
    room_models = await room_repo.list()
    timeslot_models = await timeslot_repo.list()
    lesson_models = await lesson_repo.list()
    constraint_models = await constraint_repo.list()

    if centre_id:
        teacher_models = [t for t in teacher_models if t.centre_id == centre_id or t.centre_id is None]
        group_models = [g for g in group_models if g.centre_id == centre_id or g.centre_id is None]
        room_models = [r for r in room_models if r.centre_id == centre_id or r.centre_id is None]

    subjects_map = {s.id: s for s in subject_models}
    teachers_map = {t.id: t for t in teacher_models}
    groups_map = {g.id: g for g in group_models}

    teachers = [
        Teacher(id=t.id, name=t.name, code=t.code, max_hours_per_week=t.max_hours_per_week, max_hours_per_day=t.max_hours_per_day)
        for t in teacher_models
    ]
    groups = [Group(id=g.id, name=g.name, code=g.code, size=g.size, year=g.year) for g in group_models]
    rooms = [Room(id=r.id, name=r.name, code=r.code, capacity=r.capacity, is_lab=r.is_lab) for r in room_models]
    timeslots = [
        TimeSlot(
            id=ts.id,
            slot_index=ts.slot_index or ts.id,
            day=_day_from_str(ts.day),
            start_hour=ts.start_hour,
            start_minute=ts.start_minute,
            end_hour=ts.end_hour,
            end_minute=ts.end_minute,
        )
        for ts in timeslot_models
    ]

    lessons = []
    for lm in lesson_models:
        subj = subjects_map.get(lm.subject_id)
        teach = teachers_map.get(lm.teacher_id)
        grp = groups_map.get(lm.group_id)
        if not subj or not teach or not grp:
            continue
        subject = Subject(
            id=subj.id, name=subj.name, code=subj.code,
            hours_per_week=subj.hours_per_week, requires_lab=subj.requires_lab,
        )
        teacher = Teacher(
            id=teach.id, name=teach.name, code=teach.code,
            max_hours_per_week=teach.max_hours_per_week, max_hours_per_day=teach.max_hours_per_day,
        )
        group = Group(id=grp.id, name=grp.name, code=grp.code, size=grp.size, year=grp.year)
        lessons.append(Lesson(
            id=lm.id,
            subject=subject,
            teacher=teacher,
            group=group,
            hours_per_week=lm.hours_per_week,
            preferred_room_type=lm.preferred_room_type,
            fixed_slot=lm.fixed_slot,
        ))

    solver = ScheduleSolver()
    solver.load_data(lessons, teachers, groups, rooms, timeslots)

    if fixed_assignments:
        solver.set_fixed_assignments(fixed_assignments)

    for cm in constraint_models:
        if cm.enabled:
            try:
                data = json.loads(cm.data) if isinstance(cm.data, str) else cm.data
                constraint = create_constraint(
                    constraint_type=cm.type,
                    data=data,
                    is_hard=cm.is_hard,
                    weight=cm.weight,
                )
                solver.add_constraint(constraint)
            except Exception as e:
                logger.warning(f"Error loading constraint {cm.id} ({cm.type}): {e}")

    return solver


async def _save_assignments(
    session: AsyncSession,
    schedule: ScheduleModel,
    assignments: list[dict],
    fixed_map: Optional[dict[int, bool]] = None,
):
    for a in assignments:
        is_fixed = False
        if fixed_map:
            is_fixed = fixed_map.get(a["lesson_id"], False)
        sa = ScheduleAssignmentModel(
            schedule_id=schedule.id,
            lesson_id=a["lesson_id"],
            slot_index=a["slot_index"],
            room_id=a["room_id"],
            fixed=is_fixed,
        )
        session.add(sa)

    schedule.data = json.dumps(assignments)
    await session.flush()


async def generate_schedule(
    session: AsyncSession,
    name: str = "Horario",
    centre_id: Optional[int] = None,
) -> Optional[dict]:
    solver = await build_solver_from_db(session, centre_id=centre_id)
    result = solver.solve()
    if result is None:
        return None

    schedule = ScheduleModel(name=name, score=result["score"], centre_id=centre_id)
    session.add(schedule)
    await session.flush()

    await _save_assignments(session, schedule, result["assignments"])

    result["schedule_id"] = schedule.id

    result["assignments"] = await _load_full_assignments(session, schedule.id)
    return result


async def regenerate_schedule(
    session: AsyncSession,
    schedule_id: int,
    fixed_lesson_ids: Optional[set[int]] = None,
) -> Optional[dict]:
    sched = await session.get(ScheduleModel, schedule_id)
    if not sched:
        return None

    existing_result = await db_execute_assignments(session, schedule_id)
    existing_assignments = existing_result.scalars().all()

    fixed_map = {}
    fixed_assignments = []
    for a in existing_assignments:
        if fixed_lesson_ids and a.lesson_id in fixed_lesson_ids:
            fixed_assignments.append({
                "lesson_id": a.lesson_id,
                "slot_index": a.slot_index,
                "room_id": a.room_id,
            })
            fixed_map[a.lesson_id] = True

    solver = await build_solver_from_db(session, fixed_assignments=fixed_assignments, centre_id=sched.centre_id)
    result = solver.solve()
    if result is None:
        return None

    sched.score = result["score"]

    await session.execute(
        select(ScheduleAssignmentModel).where(ScheduleAssignmentModel.schedule_id == schedule_id)
    )
    for a in existing_assignments:
        await session.delete(a)
    await session.flush()

    await _save_assignments(session, sched, result["assignments"], fixed_map)

    result["schedule_id"] = schedule_id
    result["assignments"] = await _load_full_assignments(session, schedule_id)
    return result


async def _load_full_assignments(session: AsyncSession, schedule_id: int) -> list:
    result = await session.execute(
        select(ScheduleAssignmentModel)
        .where(ScheduleAssignmentModel.schedule_id == schedule_id)
        .options(selectinload(ScheduleAssignmentModel.lesson), selectinload(ScheduleAssignmentModel.room))
    )
    return list(result.scalars().all())


async def db_execute_assignments(session: AsyncSession, schedule_id: int):
    return await session.execute(
        select(ScheduleAssignmentModel)
        .where(ScheduleAssignmentModel.schedule_id == schedule_id)
        .options(selectinload(ScheduleAssignmentModel.lesson))
    )
