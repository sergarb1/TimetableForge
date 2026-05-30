from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from app.core.database import get_db
from app.models.orm_models import CentreModel

router = APIRouter()


class CentreOut(BaseModel):
    id: int
    name: str
    code: str
    address: Optional[str] = None


class CentreCreate(BaseModel):
    name: str
    code: str
    address: Optional[str] = None


class CentreUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    address: Optional[str] = None


@router.get("", response_model=list[CentreOut])
async def list_centres(db: AsyncSession = Depends(get_db)):
    from sqlalchemy import select
    result = await db.execute(select(CentreModel).order_by(CentreModel.id))
    return [CentreOut(id=c.id, name=c.name, code=c.code, address=c.address) for c in result.scalars().all()]


@router.post("", response_model=CentreOut, status_code=201)
async def create_centre(data: CentreCreate, db: AsyncSession = Depends(get_db)):
    centre = CentreModel(name=data.name, code=data.code, address=data.address)
    db.add(centre)
    await db.flush()
    return CentreOut(id=centre.id, name=centre.name, code=centre.code, address=centre.address)


@router.get("/{centre_id}", response_model=CentreOut)
async def get_centre(centre_id: int, db: AsyncSession = Depends(get_db)):
    centre = await db.get(CentreModel, centre_id)
    if not centre:
        raise HTTPException(404, "Centre not found")
    return CentreOut(id=centre.id, name=centre.name, code=centre.code, address=centre.address)


@router.put("/{centre_id}", response_model=CentreOut)
async def update_centre(centre_id: int, data: CentreUpdate, db: AsyncSession = Depends(get_db)):
    centre = await db.get(CentreModel, centre_id)
    if not centre:
        raise HTTPException(404, "Centre not found")
    if data.name is not None:
        centre.name = data.name
    if data.code is not None:
        centre.code = data.code
    if data.address is not None:
        centre.address = data.address
    await db.flush()
    return CentreOut(id=centre.id, name=centre.name, code=centre.code, address=centre.address)


@router.delete("/{centre_id}", status_code=204)
async def delete_centre(centre_id: int, db: AsyncSession = Depends(get_db)):
    centre = await db.get(CentreModel, centre_id)
    if not centre:
        raise HTTPException(404, "Centre not found")
    await db.delete(centre)
    await db.flush()
