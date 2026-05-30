import io
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.domain.entities import TimeSlot as TimeSlotEntity
from app.models.orm_models import LessonModel, ScheduleAssignmentModel, ScheduleModel, TimeSlotModel
from app.services.exporter import ScheduleExporter

router = APIRouter()


def _ts_from_orm(slot: TimeSlotModel) -> TimeSlotEntity:
    return TimeSlotEntity(
        id=slot.id,
        slot_index=slot.slot_index or slot.id,
        day=slot.day,
        start_hour=slot.start_hour,
        start_minute=slot.start_minute,
        end_hour=slot.end_hour,
        end_minute=slot.end_minute,
    )


async def _load_assignments(schedule_id: int, db: AsyncSession):
    result = await db.execute(
        select(ScheduleAssignmentModel)
        .where(ScheduleAssignmentModel.schedule_id == schedule_id)
        .options(
            selectinload(ScheduleAssignmentModel.lesson).selectinload(LessonModel.subject),
            selectinload(ScheduleAssignmentModel.lesson).selectinload(LessonModel.teacher),
            selectinload(ScheduleAssignmentModel.lesson).selectinload(LessonModel.group),
            selectinload(ScheduleAssignmentModel.room),
        )
    )
    return result.scalars().all()


def _enrich_assignments(assignments):
    result = []
    for a in assignments:
        result.append({
            "lesson_id": a.lesson_id,
            "slot_index": a.slot_index,
            "room_id": a.room_id,
            "subject_name": a.lesson.subject.name if a.lesson and a.lesson.subject else None,
            "teacher_name": a.lesson.teacher.name if a.lesson and a.lesson.teacher else None,
            "group_name": a.lesson.group.name if a.lesson and a.lesson.group else None,
            "room_name": a.room.name if a.room else None,
        })
    return result


@router.get("/excel/{schedule_id}")
async def export_excel(schedule_id: int, db: AsyncSession = Depends(get_db)):
    sched = await db.get(ScheduleModel, schedule_id)
    if not sched:
        raise HTTPException(404, "Schedule not found")

    assignments = await _load_assignments(schedule_id, db)
    result2 = await db.execute(select(TimeSlotModel))
    timeslots = [_ts_from_orm(s) for s in result2.scalars().all()]

    enriched = _enrich_assignments(assignments)
    bytes_data = ScheduleExporter.to_excel(enriched, timeslots, title=f"Horario #{schedule_id}")
    filename = f"horario_{schedule_id}_{datetime.now().strftime('%Y%m%d')}.xlsx"
    return Response(
        content=bytes_data,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@router.get("/pdf/{schedule_id}")
async def export_pdf(schedule_id: int, db: AsyncSession = Depends(get_db)):
    sched = await db.get(ScheduleModel, schedule_id)
    if not sched:
        raise HTTPException(404, "Schedule not found")

    assignments = await _load_assignments(schedule_id, db)
    result2 = await db.execute(select(TimeSlotModel))
    timeslots = [_ts_from_orm(s) for s in result2.scalars().all()]

    enriched = _enrich_assignments(assignments)
    bytes_data = ScheduleExporter.to_pdf(enriched, timeslots, title=f"Horario #{schedule_id}")
    filename = f"horario_{schedule_id}_{datetime.now().strftime('%Y%m%d')}.pdf"
    return Response(
        content=bytes_data,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@router.get("/excel/teacher/{schedule_id}/{teacher_id}")
async def export_teacher_excel(schedule_id: int, teacher_id: int, db: AsyncSession = Depends(get_db)):
    sched = await db.get(ScheduleModel, schedule_id)
    if not sched:
        raise HTTPException(404, "Schedule not found")

    all_assignments = await _load_assignments(schedule_id, db)
    filtered = [a for a in all_assignments if a.lesson and a.lesson.teacher_id == teacher_id]
    if not filtered:
        raise HTTPException(404, "No assignments found for this teacher")

    result2 = await db.execute(select(TimeSlotModel))
    timeslots = [_ts_from_orm(s) for s in result2.scalars().all()]
    enriched = _enrich_assignments(filtered)

    bytes_data = ScheduleExporter.to_excel(enriched, timeslots, title=f"Profesor {filtered[0].lesson.teacher.name}")
    return Response(
        content=bytes_data,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=profesor_{teacher_id}.xlsx"},
    )


@router.get("/pdf/teacher/{schedule_id}/{teacher_id}")
async def export_teacher_pdf(schedule_id: int, teacher_id: int, db: AsyncSession = Depends(get_db)):
    sched = await db.get(ScheduleModel, schedule_id)
    if not sched:
        raise HTTPException(404, "Schedule not found")

    all_assignments = await _load_assignments(schedule_id, db)
    filtered = [a for a in all_assignments if a.lesson and a.lesson.teacher_id == teacher_id]
    if not filtered:
        raise HTTPException(404, "No assignments found for this teacher")

    result2 = await db.execute(select(TimeSlotModel))
    timeslots = [_ts_from_orm(s) for s in result2.scalars().all()]
    enriched = _enrich_assignments(filtered)

    bytes_data = ScheduleExporter.to_pdf(enriched, timeslots, title=f"Profesor {filtered[0].lesson.teacher.name}")
    return Response(
        content=bytes_data,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=profesor_{teacher_id}.pdf"},
    )


@router.get("/excel/group/{schedule_id}/{group_id}")
async def export_group_excel(schedule_id: int, group_id: int, db: AsyncSession = Depends(get_db)):
    sched = await db.get(ScheduleModel, schedule_id)
    if not sched:
        raise HTTPException(404, "Schedule not found")

    all_assignments = await _load_assignments(schedule_id, db)
    filtered = [a for a in all_assignments if a.lesson and a.lesson.group_id == group_id]
    if not filtered:
        raise HTTPException(404, "No assignments found for this group")

    result2 = await db.execute(select(TimeSlotModel))
    timeslots = [_ts_from_orm(s) for s in result2.scalars().all()]
    enriched = _enrich_assignments(filtered)

    bytes_data = ScheduleExporter.to_excel(enriched, timeslots, title=f"Grupo {filtered[0].lesson.group.name}")
    return Response(
        content=bytes_data,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=grupo_{group_id}.xlsx"},
    )


@router.get("/pdf/group/{schedule_id}/{group_id}")
async def export_group_pdf(schedule_id: int, group_id: int, db: AsyncSession = Depends(get_db)):
    sched = await db.get(ScheduleModel, schedule_id)
    if not sched:
        raise HTTPException(404, "Schedule not found")

    all_assignments = await _load_assignments(schedule_id, db)
    filtered = [a for a in all_assignments if a.lesson and a.lesson.group_id == group_id]
    if not filtered:
        raise HTTPException(404, "No assignments found for this group")

    result2 = await db.execute(select(TimeSlotModel))
    timeslots = [_ts_from_orm(s) for s in result2.scalars().all()]
    enriched = _enrich_assignments(filtered)

    bytes_data = ScheduleExporter.to_pdf(enriched, timeslots, title=f"Grupo {filtered[0].lesson.group.name}")
    return Response(
        content=bytes_data,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=grupo_{group_id}.pdf"},
    )


@router.get("/csv/{schedule_id}")
async def export_csv(schedule_id: int, db: AsyncSession = Depends(get_db)):
    sched = await db.get(ScheduleModel, schedule_id)
    if not sched:
        raise HTTPException(404, "Schedule not found")

    assignments = await _load_assignments(schedule_id, db)
    result2 = await db.execute(select(TimeSlotModel))
    timeslots = [_ts_from_orm(s) for s in result2.scalars().all()]
    enriched = _enrich_assignments(assignments)

    bytes_data = ScheduleExporter.to_csv(enriched, timeslots, title=f"Horario #{schedule_id}")
    return Response(
        content=bytes_data,
        media_type="text/csv; charset=utf-8-sig",
        headers={"Content-Disposition": f"attachment; filename=horario_{schedule_id}.csv"},
    )
