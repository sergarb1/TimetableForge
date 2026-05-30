import json

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.models.orm_models import (
    LessonModel,
    RoomModel,
    ScheduleAssignmentModel,
    ScheduleModel,
    TimeSlotModel,
)
from sqlalchemy.orm import selectinload
from app.repositories.repositories import ScheduleRepository
from app.schemas.schemas import (
    ScheduleGenerateRequest,
    ScheduleResponse,
    ScheduledLessonResponse,
)
from app.services.schedule_service import generate_schedule, regenerate_schedule

router = APIRouter()


@router.get("", response_model=list[ScheduleResponse])
async def list_schedules(db: AsyncSession = Depends(get_db)):
    repo = ScheduleRepository(db)
    models = await repo.list()
    result = []
    for m in models:
        assignments_result = await db.execute(
            select(ScheduleAssignmentModel)
            .where(ScheduleAssignmentModel.schedule_id == m.id)
            .options(selectinload(ScheduleAssignmentModel.lesson), selectinload(ScheduleAssignmentModel.room))
        )
        assignments = assignments_result.scalars().all()
        enriched = await _enrich_assignments_db(assignments, db)
        result.append(ScheduleResponse(
            id=m.id, name=m.name, score=m.score, lessons=enriched,
        ))
    return result


@router.get("/{schedule_id}", response_model=ScheduleResponse)
async def get_schedule(schedule_id: int, db: AsyncSession = Depends(get_db)):
    m = await db.get(ScheduleModel, schedule_id)
    if not m:
        raise HTTPException(status_code=404, detail="Schedule not found")

    assignments_result = await db.execute(
        select(ScheduleAssignmentModel)
        .where(ScheduleAssignmentModel.schedule_id == schedule_id)
        .options(selectinload(ScheduleAssignmentModel.lesson), selectinload(ScheduleAssignmentModel.room))
    )
    assignments = assignments_result.scalars().all()
    enriched = await _enrich_assignments_db(assignments, db)
    return ScheduleResponse(
        id=m.id, name=m.name, score=m.score, lessons=enriched,
    )


@router.post("/generate", response_model=ScheduleResponse, status_code=201)
async def create_schedule(req: ScheduleGenerateRequest, db: AsyncSession = Depends(get_db)):
    result = await generate_schedule(db, req.name, centre_id=req.centre_id)
    if result is None:
        raise HTTPException(status_code=422, detail="No feasible schedule found. Check constraints.")

    enriched = await _enrich_assignments_db(result["assignments"], db)
    return ScheduleResponse(
        id=result["schedule_id"],
        name=req.name,
        score=result["score"],
        lessons=enriched,
    )


@router.post("/{schedule_id}/regenerate", response_model=ScheduleResponse)
async def regenerate_existing(
    schedule_id: int,
    fixed_ids: str = Query("", description="Comma-separated lesson IDs to fix"),
    db: AsyncSession = Depends(get_db),
):
    m = await db.get(ScheduleModel, schedule_id)
    if not m:
        raise HTTPException(404, "Schedule not found")

    fixed_set = {int(x) for x in fixed_ids.split(",") if x.strip()}
    result = await regenerate_schedule(db, schedule_id, fixed_lesson_ids=fixed_set)
    if result is None:
        raise HTTPException(status_code=422, detail="No feasible schedule found. Check constraints.")

    enriched = await _enrich_assignments_db(result["assignments"], db)
    return ScheduleResponse(
        id=result["schedule_id"],
        name=m.name,
        score=result["score"],
        lessons=enriched,
    )


@router.delete("/{schedule_id}", status_code=204)
async def delete_schedule(schedule_id: int, db: AsyncSession = Depends(get_db)):
    repo = ScheduleRepository(db)
    deleted = await repo.delete(schedule_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Schedule not found")


async def _enrich_assignments_db(assignments: list[ScheduleAssignmentModel], db: AsyncSession) -> list[ScheduledLessonResponse]:
    timeslots = await db.execute(select(TimeSlotModel))
    timeslot_map = {ts.slot_index: ts for ts in timeslots.scalars().all()}

    rooms = await db.execute(select(RoomModel))
    room_map = {r.id: r for r in rooms.scalars().all()}

    lesson_ids = [a.lesson_id for a in assignments]
    lessons_db = await db.execute(
        select(LessonModel)
        .where(LessonModel.id.in_(lesson_ids))
        .options(selectinload(LessonModel.subject), selectinload(LessonModel.teacher), selectinload(LessonModel.group))
    )
    lesson_map = {l.id: l for l in lessons_db.scalars().all()}

    enriched = []
    for a in assignments:
        ts = timeslot_map.get(a.slot_index)
        room = room_map.get(a.room_id)
        lesson = lesson_map.get(a.lesson_id)
        enriched.append(ScheduledLessonResponse(
            lesson_id=a.lesson_id,
            slot_index=a.slot_index,
            room_id=a.room_id,
            subject_name=lesson.subject.name if lesson and lesson.subject else "",
            teacher_name=lesson.teacher.name if lesson and lesson.teacher else "",
            group_name=lesson.group.name if lesson and lesson.group else "",
            room_name=room.name if room else "",
            day=ts.day if ts else "",
            start_time=f"{ts.start_hour:02d}:{ts.start_minute:02d}" if ts else "",
            end_time=f"{ts.end_hour:02d}:{ts.end_minute:02d}" if ts else "",
            fixed=a.fixed,
        ))
    return enriched
