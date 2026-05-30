from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.repositories.repositories import GroupRepository
from app.schemas.schemas import GroupCreate, GroupResponse

router = APIRouter()


@router.get("", response_model=list[GroupResponse])
async def list_groups(db: AsyncSession = Depends(get_db)):
    repo = GroupRepository(db)
    return await repo.list()


@router.get("/{group_id}", response_model=GroupResponse)
async def get_group(group_id: int, db: AsyncSession = Depends(get_db)):
    repo = GroupRepository(db)
    group = await repo.get(group_id)
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")
    return group


@router.post("", response_model=GroupResponse, status_code=201)
async def create_group(data: GroupCreate, db: AsyncSession = Depends(get_db)):
    repo = GroupRepository(db)
    return await repo.create(data.model_dump())


@router.put("/{group_id}", response_model=GroupResponse)
async def update_group(group_id: int, data: GroupCreate, db: AsyncSession = Depends(get_db)):
    repo = GroupRepository(db)
    group = await repo.update(group_id, data.model_dump())
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")
    return group


@router.delete("/{group_id}", status_code=204)
async def delete_group(group_id: int, db: AsyncSession = Depends(get_db)):
    repo = GroupRepository(db)
    deleted = await repo.delete(group_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Group not found")
