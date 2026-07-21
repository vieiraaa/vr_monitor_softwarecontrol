import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import require_role
from app.core.security import hash_password
from app.db.session import get_db
from app.models.user import User, UserRole
from app.schemas.user import UserCreate, UserOut, UserUpdate

router = APIRouter(prefix="/users", tags=["users"])

admin_only = require_role(UserRole.admin)


async def _get_user_or_404(user_id: uuid.UUID, db: AsyncSession) -> User:
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.get("", response_model=list[UserOut], dependencies=[Depends(admin_only)])
async def list_users(db: AsyncSession = Depends(get_db)) -> list[User]:
    result = await db.execute(select(User).order_by(User.name))
    return list(result.scalars().all())


@router.post(
    "", response_model=UserOut, status_code=status.HTTP_201_CREATED, dependencies=[Depends(admin_only)]
)
async def create_user(payload: UserCreate, db: AsyncSession = Depends(get_db)) -> User:
    user = User(
        name=payload.name,
        email=payload.email,
        password_hash=hash_password(payload.password),
        role=payload.role,
    )
    db.add(user)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="A user with this email already exists"
        ) from None
    await db.refresh(user)
    return user


@router.put("/{user_id}", response_model=UserOut, dependencies=[Depends(admin_only)])
async def update_user(
    user_id: uuid.UUID, payload: UserUpdate, db: AsyncSession = Depends(get_db)
) -> User:
    user = await _get_user_or_404(user_id, db)
    updates = payload.model_dump(exclude_unset=True)

    if "password" in updates:
        password = updates.pop("password")
        if password:
            user.password_hash = hash_password(password)

    for field, value in updates.items():
        setattr(user, field, value)

    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="A user with this email already exists"
        ) from None
    await db.refresh(user)
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(admin_only)])
async def deactivate_user(user_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> None:
    # Soft delete: keeps the row (and its audit trail — created_by on alert rules,
    # etc.) but blocks login, matching the Fase 4 decision.
    user = await _get_user_or_404(user_id, db)
    user.is_active = False
    await db.commit()
