from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.repositories.repositories import SubjectRepository
from app.schemas.schemas import SubjectCreate, SubjectResponse

router = APIRouter()


@router.get("", response_model=list[SubjectResponse])
async def list_subjects(db: AsyncSession = Depends(get_db)):
    repo = SubjectRepository(db)
    return await repo.list()


@router.get("/{subject_id}", response_model=SubjectResponse)
async def get_subject(subject_id: int, db: AsyncSession = Depends(get_db)):
    repo = SubjectRepository(db)
    subject = await repo.get(subject_id)
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")
    return subject


@router.post("", response_model=SubjectResponse, status_code=201)
async def create_subject(data: SubjectCreate, db: AsyncSession = Depends(get_db)):
    repo = SubjectRepository(db)
    return await repo.create(data.model_dump())


@router.put("/{subject_id}", response_model=SubjectResponse)
async def update_subject(subject_id: int, data: SubjectCreate, db: AsyncSession = Depends(get_db)):
    repo = SubjectRepository(db)
    subject = await repo.update(subject_id, data.model_dump())
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")
    return subject


@router.delete("/{subject_id}", status_code=204)
async def delete_subject(subject_id: int, db: AsyncSession = Depends(get_db)):
    repo = SubjectRepository(db)
    deleted = await repo.delete(subject_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Subject not found")
