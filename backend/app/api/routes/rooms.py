from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.repositories.repositories import RoomRepository
from app.schemas.schemas import RoomCreate, RoomResponse

router = APIRouter()


@router.get("", response_model=list[RoomResponse])
async def list_rooms(db: AsyncSession = Depends(get_db)):
    repo = RoomRepository(db)
    return await repo.list()


@router.get("/{room_id}", response_model=RoomResponse)
async def get_room(room_id: int, db: AsyncSession = Depends(get_db)):
    repo = RoomRepository(db)
    room = await repo.get(room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    return room


@router.post("", response_model=RoomResponse, status_code=201)
async def create_room(data: RoomCreate, db: AsyncSession = Depends(get_db)):
    repo = RoomRepository(db)
    return await repo.create(data.model_dump())


@router.put("/{room_id}", response_model=RoomResponse)
async def update_room(room_id: int, data: RoomCreate, db: AsyncSession = Depends(get_db)):
    repo = RoomRepository(db)
    room = await repo.update(room_id, data.model_dump())
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    return room


@router.delete("/{room_id}", status_code=204)
async def delete_room(room_id: int, db: AsyncSession = Depends(get_db)):
    repo = RoomRepository(db)
    deleted = await repo.delete(room_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Room not found")
