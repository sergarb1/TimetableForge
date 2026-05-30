"""Generate a schedule and export PDF/XLSX without a running server."""
import asyncio
import os

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.core.database import async_session
from app.domain.entities import TimeSlot as TimeSlotEntity
from app.models.orm_models import (
    LessonModel, ScheduleAssignmentModel, ScheduleModel, TimeSlotModel,
    GroupModel, TeacherModel,
)
from app.services.exporter import ScheduleExporter
from app.services.schedule_service import generate_schedule


def _ts_from_orm(slot):
    return TimeSlotEntity(
        id=slot.id, slot_index=slot.slot_index or slot.id,
        day=slot.day, start_hour=slot.start_hour, start_minute=slot.start_minute,
        end_hour=slot.end_hour, end_minute=slot.end_minute,
    )


async def load_assignments(schedule_id, session):
    result = await session.execute(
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


def enrich(assignments):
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


async def main():
    async with async_session() as session:
        print("Generating schedule...")
        result = await generate_schedule(session, name="Horario 2025-2026", centre_id=1)
        if result is None:
            print("ERROR: Solver returned None (infeasible)")
            return

        schedule_id = result["schedule_id"]
        score = result["score"]
        print(f"Schedule #{schedule_id} generated, score={score}")

        timeslots = [
            _ts_from_orm(s)
            for s in (await session.execute(select(TimeSlotModel))).scalars().all()
        ]

        # Full schedule PDF
        all_assignments = await load_assignments(schedule_id, session)
        enriched = enrich(all_assignments)
        pdf_data = ScheduleExporter.to_pdf(enriched, timeslots, title=f"Horario Completo #{schedule_id}")
        pdf_path = f"/home/sergi/Escritorio/horarios/horario_completo_{schedule_id}.pdf"
        with open(pdf_path, "wb") as f:
            f.write(pdf_data)
        print(f"PDF exported: {pdf_path}")

        xlsx_data = ScheduleExporter.to_excel(enriched, timeslots, title=f"Horario Completo #{schedule_id}")
        xlsx_path = f"/home/sergi/Escritorio/horarios/horario_completo_{schedule_id}.xlsx"
        with open(xlsx_path, "wb") as f:
            f.write(xlsx_data)
        print(f"XLSX exported: {xlsx_path}")

        # Per-group PDFs
        groups = (await session.execute(select(GroupModel))).scalars().all()
        for g in groups:
            filtered = [a for a in all_assignments if a.lesson and a.lesson.group_id == g.id]
            if not filtered:
                continue
            enriched_g = enrich(filtered)
            pdf_data = ScheduleExporter.to_pdf(enriched_g, timeslots, title=f"Grupo {g.name}")
            path = f"/home/sergi/Escritorio/horarios/horario_{g.code}.pdf"
            with open(path, "wb") as f:
                f.write(pdf_data)
            print(f"  Group PDF: {path}")

        # Per-teacher PDFs
        teachers = (await session.execute(select(TeacherModel))).scalars().all()
        os.makedirs("/home/sergi/Escritorio/horarios/profesores", exist_ok=True)
        for t in teachers:
            filtered = [a for a in all_assignments if a.lesson and a.lesson.teacher_id == t.id]
            if not filtered:
                continue
            enriched_t = enrich(filtered)
            pdf_data = ScheduleExporter.to_pdf(enriched_t, timeslots, title=f"Profesor {t.name}")
            safe_name = t.name.replace(" ", "_").replace("/", "_")
            path = f"/home/sergi/Escritorio/horarios/profesores/{t.code}_{safe_name}.pdf"
            with open(path, "wb") as f:
                f.write(pdf_data)
            print(f"  Teacher PDF: {path}")

        print("Done!")


if __name__ == "__main__":
    asyncio.run(main())
