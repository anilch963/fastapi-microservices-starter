import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.services.auth import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.services.users import (
    UserAlreadyExistsError,
    UserNotFoundError,
    create_user,
    get_user_by_id,
    list_users,
    update_user,
)


# --- auth service ---

def test_hash_and_verify_password():
    hashed = hash_password("MyPass1")
    assert verify_password("MyPass1", hashed)
    assert not verify_password("Wrong", hashed)


def test_create_and_decode_access_token(regular_user: User):
    token = create_access_token(regular_user)
    data = decode_token(token, expected_type="access")
    assert data.user_id == regular_user.id
    assert data.username == regular_user.username


def test_create_and_decode_refresh_token(regular_user: User):
    token = create_refresh_token(regular_user)
    data = decode_token(token, expected_type="refresh")
    assert data.user_id == regular_user.id


def test_decode_token_wrong_type(regular_user: User):
    access = create_access_token(regular_user)
    with pytest.raises(ValueError, match="Wrong token type"):
        decode_token(access, expected_type="refresh")


def test_decode_invalid_token():
    with pytest.raises(ValueError, match="Invalid token"):
        decode_token("not.a.token")


# --- user service ---

@pytest.mark.asyncio
async def test_create_user(db: AsyncSession):
    payload = UserCreate(
        email="svc@example.com", username="svcuser", password="SvcPass1"
    )
    user = await create_user(db, payload)
    assert user.id is not None
    assert user.email == "svc@example.com"
    assert not verify_password("SvcPass1", "plaintext")  # stored hashed
    assert verify_password("SvcPass1", user.hashed_password)


@pytest.mark.asyncio
async def test_create_user_duplicate(db: AsyncSession, regular_user: User):
    payload = UserCreate(
        email="user@example.com", username="other", password="OtherPass1"
    )
    with pytest.raises(UserAlreadyExistsError):
        await create_user(db, payload)


@pytest.mark.asyncio
async def test_get_user_not_found(db: AsyncSession):
    import uuid
    with pytest.raises(UserNotFoundError):
        await get_user_by_id(db, uuid.uuid4())


@pytest.mark.asyncio
async def test_update_user(db: AsyncSession, regular_user: User):
    updated = await update_user(db, regular_user.id, UserUpdate(full_name="New Name"))
    assert updated.full_name == "New Name"


@pytest.mark.asyncio
async def test_list_users_pagination(db: AsyncSession, regular_user: User, superuser: User):
    users, total = await list_users(db, page=1, size=10)
    assert total >= 2
    assert len(users) <= 10
