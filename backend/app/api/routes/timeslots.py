from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.repositories.repositories import TimeSlotRepository
from app.schemas.schemas import TimeSlotCreate, TimeSlotResponse

router = APIRouter()


@router.get("", response_model=list[TimeSlotResponse])
async def list_timeslots(db: AsyncSession = Depends(get_db)):
    repo = TimeSlotRepository(db)
    return await repo.list()


@router.get("/{timeslot_id}", response_model=TimeSlotResponse)
async def get_timeslot(timeslot_id: int, db: AsyncSession = Depends(get_db)):
    repo = TimeSlotRepository(db)
    ts = await repo.get(timeslot_id)
    if not ts:
        raise HTTPException(status_code=404, detail="TimeSlot not found")
    return ts


@router.post("", response_model=TimeSlotResponse, status_code=201)
async def create_timeslot(data: TimeSlotCreate, db: AsyncSession = Depends(get_db)):
    repo = TimeSlotRepository(db)
    dump = data.model_dump()
    dump["day"] = dump["day"].value
    return await repo.create(dump)


@router.delete("/{timeslot_id}", status_code=204)
async def delete_timeslot(timeslot_id: int, db: AsyncSession = Depends(get_db)):
    repo = TimeSlotRepository(db)
    deleted = await repo.delete(timeslot_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="TimeSlot not found")
