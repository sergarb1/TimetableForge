import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.constraints.base import create_constraint, list_constraint_types
from app.core.database import get_db
from app.repositories.repositories import ConstraintRepository
from app.schemas.schemas import ConstraintCreate, ConstraintExplanation, ConstraintResponse

router = APIRouter()


@router.get("", response_model=list[ConstraintResponse])
async def list_constraints(db: AsyncSession = Depends(get_db)):
    repo = ConstraintRepository(db)
    models = await repo.list()
    result = []
    for m in models:
        data = json.loads(m.data) if isinstance(m.data, str) else m.data
        result.append(ConstraintResponse(
            id=m.id, type=m.type, data=data,
            is_hard=m.is_hard, weight=m.weight, enabled=m.enabled,
        ))
    return result


@router.get("/types", response_model=list[str])
async def get_constraint_types():
    return list_constraint_types()


@router.get("/{constraint_id}", response_model=ConstraintResponse)
async def get_constraint(constraint_id: int, db: AsyncSession = Depends(get_db)):
    repo = ConstraintRepository(db)
    m = await repo.get(constraint_id)
    if not m:
        raise HTTPException(status_code=404, detail="Constraint not found")
    data = json.loads(m.data) if isinstance(m.data, str) else m.data
    return ConstraintResponse(
        id=m.id, type=m.type, data=data,
        is_hard=m.is_hard, weight=m.weight, enabled=m.enabled,
    )


@router.post("", response_model=ConstraintResponse, status_code=201)
async def create_constraint_endpoint(data: ConstraintCreate, db: AsyncSession = Depends(get_db)):
    constraint = create_constraint(data.type, data.data, data.is_hard, data.weight)
    errors = constraint.validate()
    if errors:
        raise HTTPException(status_code=422, detail=f"Invalid constraint: {errors}")

    repo = ConstraintRepository(db)
    m = await repo.create(data.model_dump())

    return ConstraintResponse(
        id=m.id, type=m.type, data=data.data,
        is_hard=m.is_hard, weight=m.weight, enabled=m.enabled,
    )


@router.put("/{constraint_id}", response_model=ConstraintResponse)
async def update_constraint(constraint_id: int, data: ConstraintCreate, db: AsyncSession = Depends(get_db)):
    repo = ConstraintRepository(db)
    m = await repo.update(constraint_id, data.model_dump(exclude_unset=True))
    if not m:
        raise HTTPException(status_code=404, detail="Constraint not found")
    resp_data = json.loads(m.data) if isinstance(m.data, str) else m.data
    return ConstraintResponse(
        id=m.id, type=m.type, data=resp_data,
        is_hard=m.is_hard, weight=m.weight, enabled=m.enabled,
    )


@router.delete("/{constraint_id}", status_code=204)
async def delete_constraint(constraint_id: int, db: AsyncSession = Depends(get_db)):
    repo = ConstraintRepository(db)
    deleted = await repo.delete(constraint_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Constraint not found")


@router.post("/explain", response_model=ConstraintExplanation)
async def explain_constraint(data: ConstraintCreate):
    constraint = create_constraint(data.type, data.data, data.is_hard, data.weight)
    return ConstraintExplanation(
        type=data.type,
        data=data.data,
        is_hard=data.is_hard,
        explanation=constraint.explain(),
    )
