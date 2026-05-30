from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.repositories.repositories import LessonRepository
from app.schemas.schemas import LessonCreate, LessonResponse

router = APIRouter()


@router.get("", response_model=list[LessonResponse])
async def list_lessons(db: AsyncSession = Depends(get_db)):
    repo = LessonRepository(db)
    return await repo.list()


@router.get("/{lesson_id}", response_model=LessonResponse)
async def get_lesson(lesson_id: int, db: AsyncSession = Depends(get_db)):
    repo = LessonRepository(db)
    lesson = await repo.get(lesson_id)
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")
    return lesson


@router.post("", response_model=LessonResponse, status_code=201)
async def create_lesson(data: LessonCreate, db: AsyncSession = Depends(get_db)):
    repo = LessonRepository(db)
    return await repo.create(data.model_dump())


@router.put("/{lesson_id}", response_model=LessonResponse)
async def update_lesson(lesson_id: int, data: LessonCreate, db: AsyncSession = Depends(get_db)):
    repo = LessonRepository(db)
    lesson = await repo.update(lesson_id, data.model_dump())
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")
    return lesson


@router.delete("/{lesson_id}", status_code=204)
async def delete_lesson(lesson_id: int, db: AsyncSession = Depends(get_db)):
    repo = LessonRepository(db)
    deleted = await repo.delete(lesson_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Lesson not found")
