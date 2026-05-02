import math
import uuid

from fastapi import APIRouter, HTTPException, Query, status

from app.dependencies import CurrentUser, DBDep, SuperUser
from app.schemas.user import UserCreate, UserPage, UserPublic, UserUpdate
from app.services.users import (
    UserAlreadyExistsError,
    UserNotFoundError,
    create_user,
    get_user_by_id,
    list_users,
    update_user,
)

router = APIRouter(prefix="/users", tags=["users"])


@router.post("", response_model=UserPublic, status_code=status.HTTP_201_CREATED)
async def register(payload: UserCreate, db: DBDep = None):
    try:
        return await create_user(db, payload)
    except UserAlreadyExistsError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))


@router.get("/me", response_model=UserPublic)
async def get_me(current_user: CurrentUser):
    return current_user


@router.patch("/me", response_model=UserPublic)
async def update_me(payload: UserUpdate, current_user: CurrentUser, db: DBDep = None):
    return await update_user(db, current_user.id, payload)


@router.get("", response_model=UserPage)
async def get_users(
    db: DBDep = None,
    _: SuperUser = None,
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
):
    users, total = await list_users(db, page=page, size=size)
    return UserPage(
        items=users,
        total=total,
        page=page,
        size=size,
        pages=math.ceil(total / size) if total else 1,
    )


@router.get("/{user_id}", response_model=UserPublic)
async def get_user(user_id: uuid.UUID, db: DBDep = None, _: SuperUser = None):
    try:
        return await get_user_by_id(db, user_id)
    except UserNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
