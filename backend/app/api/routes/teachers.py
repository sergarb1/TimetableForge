from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.repositories.repositories import TeacherRepository
from app.schemas.schemas import TeacherCreate, TeacherResponse

router = APIRouter()


@router.get("", response_model=list[TeacherResponse])
async def list_teachers(db: AsyncSession = Depends(get_db)):
    repo = TeacherRepository(db)
    return await repo.list()


@router.get("/{teacher_id}", response_model=TeacherResponse)
async def get_teacher(teacher_id: int, db: AsyncSession = Depends(get_db)):
    repo = TeacherRepository(db)
    teacher = await repo.get(teacher_id)
    if not teacher:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Teacher not found")
    return teacher


@router.post("", response_model=TeacherResponse, status_code=201)
async def create_teacher(data: TeacherCreate, db: AsyncSession = Depends(get_db)):
    repo = TeacherRepository(db)
    return await repo.create(data.model_dump())


@router.put("/{teacher_id}", response_model=TeacherResponse)
async def update_teacher(teacher_id: int, data: TeacherCreate, db: AsyncSession = Depends(get_db)):
    repo = TeacherRepository(db)
    teacher = await repo.update(teacher_id, data.model_dump())
    if not teacher:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Teacher not found")
    return teacher


@router.delete("/{teacher_id}", status_code=204)
async def delete_teacher(teacher_id: int, db: AsyncSession = Depends(get_db)):
    repo = TeacherRepository(db)
    deleted = await repo.delete(teacher_id)
    if not deleted:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Teacher not found")
