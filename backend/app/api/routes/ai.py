from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.service import AIService
from app.constraints.base import create_constraint, list_constraint_types
from app.core.database import get_db
from app.schemas.schemas import (
    ConflictExplanationRequest,
    ConflictExplanationResponse,
    ConstraintCreate,
    NLConstraintRequest,
    NLConstraintResponse,
)
from app.services.schedule_service import build_solver_from_db

router = APIRouter()


@router.get("/constraint-types", response_model=list[str])
async def get_ai_constraint_types():
    return list_constraint_types()


@router.post("/parse-constraint", response_model=NLConstraintResponse)
async def parse_constraint(req: NLConstraintRequest, db: AsyncSession = Depends(get_db)):
    ai = AIService()
    try:
        result = await ai.parse_natural_language_constraint(req.text)
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))

    return NLConstraintResponse(
        constraint=ConstraintCreate(
            type=result["type"],
            data=result.get("data", {}),
            is_hard=result.get("is_hard", True),
            weight=result.get("weight", 1.0),
        ),
        explanation=f"Restricción detectada: {result['type']}",
    )


@router.post("/explain-conflicts", response_model=ConflictExplanationResponse)
async def explain_conflicts(req: ConflictExplanationRequest, db: AsyncSession = Depends(get_db)):
    ai = AIService()
    try:
        solver = await build_solver_from_db(db)
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Error building solver: {e}")

    infeasible = ["No feasible solution found - conflicts detected"]
    explanation = await ai.explain_schedule_conflicts(solver, infeasible)

    return ConflictExplanationResponse(
        conflicts=infeasible,
        suggestions=[explanation],
    )


@router.post("/suggest-relaxations")
async def suggest_relaxations():
    ai = AIService()
    suggestions = await ai.provider.suggest_relaxations([])
    return {"suggestions": suggestions}


@router.post("/summarize/{schedule_id}")
async def summarize_schedule(schedule_id: int, db: AsyncSession = Depends(get_db)):
    from app.repositories.repositories import ScheduleRepository

    repo = ScheduleRepository(db)
    schedule = await repo.get(schedule_id)
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")

    ai = AIService()
    import json

    lessons_data = json.loads(schedule.data) if isinstance(schedule.data, str) else schedule.data
    summary = await ai.summarize_schedule({"assignments": lessons_data, "score": schedule.score})
    return {"summary": summary, "schedule_id": schedule_id, "score": schedule.score}


@router.get("/evaluate/{schedule_id}")
async def evaluate_schedule(schedule_id: int, db: AsyncSession = Depends(get_db)):
    from app.repositories.repositories import ScheduleRepository
    from app.services.evaluator import ScheduleEvaluator
    from app.models.orm_models import TimeSlotModel
    from app.domain.entities import TimeSlot, DayOfWeek
    from sqlalchemy import select
    import json

    repo = ScheduleRepository(db)
    schedule = await repo.get(schedule_id)
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")

    assignments = json.loads(schedule.data) if isinstance(schedule.data, str) else schedule.data

    ts_models = (await db.execute(select(TimeSlotModel))).scalars().all()
    timeslots = [
        TimeSlot(id=ts.id, day=DayOfWeek[ts.day], start_hour=ts.start_hour,
                 start_minute=ts.start_minute, end_hour=ts.end_hour, end_minute=ts.end_minute)
        for ts in ts_models
    ]

    evaluation = ScheduleEvaluator.evaluate(assignments, timeslots)
    return {"schedule_id": schedule_id, "evaluation": evaluation}
