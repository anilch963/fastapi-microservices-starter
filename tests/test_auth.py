import pytest
from httpx import AsyncClient

from app.models.user import User


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient, regular_user: User):
    response = await client.post(
        "/api/v1/auth/login",
        data={"username": "testuser", "password": "SecurePass1"},
    )
    assert response.status_code == 200
    body = response.json()
    assert "access_token" in body
    assert "refresh_token" in body
    assert body["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient, regular_user: User):
    response = await client.post(
        "/api/v1/auth/login",
        data={"username": "testuser", "password": "WrongPass1"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_login_unknown_user(client: AsyncClient):
    response = await client.post(
        "/api/v1/auth/login",
        data={"username": "nobody", "password": "AnyPass1"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_refresh_token(client: AsyncClient, regular_user: User):
    login = await client.post(
        "/api/v1/auth/login",
        data={"username": "testuser", "password": "SecurePass1"},
    )
    refresh_token = login.json()["refresh_token"]

    response = await client.post(
        "/api/v1/auth/refresh",
        params={"refresh_token": refresh_token},
    )
    assert response.status_code == 200
    assert "access_token" in response.json()


@pytest.mark.asyncio
async def test_refresh_with_access_token_fails(client: AsyncClient, user_token: str):
    response = await client.post(
        "/api/v1/auth/refresh",
        params={"refresh_token": user_token},
    )
    assert response.status_code == 401
