from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from app.auth.deps import get_current_user
from app.auth.jwt import create_access_token, hash_password, verify_password
from app.core.database import get_db
from app.models.orm_models import UserModel

router = APIRouter()


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserCreate(BaseModel):
    username: str
    password: str
    email: str
    full_name: str = ""
    role: str = "user"


class UserOut(BaseModel):
    id: int
    username: str
    email: str
    full_name: str
    role: str
    disabled: bool


@router.post("/login", response_model=TokenResponse)
async def login(req: LoginRequest, db: AsyncSession = Depends(get_db)):
    from sqlalchemy import select
    result = await db.execute(select(UserModel).where(UserModel.username == req.username))
    user = result.scalar_one_or_none()
    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = create_access_token({"sub": user.username, "role": user.role})
    return TokenResponse(access_token=token)


@router.post("/register", response_model=UserOut)
async def register(req: UserCreate, db: AsyncSession = Depends(get_db)):
    from sqlalchemy import select
    existing = await db.execute(select(UserModel).where(
        (UserModel.username == req.username) | (UserModel.email == req.email)
    ))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User already exists")
    user = UserModel(
        username=req.username,
        email=req.email,
        hashed_password=hash_password(req.password),
        full_name=req.full_name,
        role=req.role,
    )
    db.add(user)
    await db.flush()
    return UserOut(
        id=user.id, username=user.username, email=user.email,
        full_name=user.full_name, role=user.role, disabled=user.disabled,
    )


@router.get("/me", response_model=UserOut)
async def me(user: UserModel = Depends(get_current_user)):
    return UserOut(
        id=user.id, username=user.username, email=user.email,
        full_name=user.full_name, role=user.role, disabled=user.disabled,
    )
