import pytest
from httpx import AsyncClient

from app.models.user import User


@pytest.mark.asyncio
async def test_register_success(client: AsyncClient):
    response = await client.post(
        "/api/v1/users",
        json={
            "email": "new@example.com",
            "username": "newuser",
            "password": "NewPass1",
        },
    )
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "new@example.com"
    assert "hashed_password" not in body


@pytest.mark.asyncio
async def test_register_weak_password(client: AsyncClient):
    response = await client.post(
        "/api/v1/users",
        json={"email": "x@example.com", "username": "xuser", "password": "weak"},
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient, regular_user: User):
    response = await client.post(
        "/api/v1/users",
        json={
            "email": "user@example.com",
            "username": "anotheruser",
            "password": "AnotherPass1",
        },
    )
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_get_me(client: AsyncClient, user_token: str):
    response = await client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert response.status_code == 200
    assert response.json()["username"] == "testuser"


@pytest.mark.asyncio
async def test_get_me_unauthenticated(client: AsyncClient):
    response = await client.get("/api/v1/users/me")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_update_me(client: AsyncClient, user_token: str):
    response = await client.patch(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"full_name": "Updated Name"},
    )
    assert response.status_code == 200
    assert response.json()["full_name"] == "Updated Name"


@pytest.mark.asyncio
async def test_list_users_requires_superuser(client: AsyncClient, user_token: str):
    response = await client.get(
        "/api/v1/users",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_list_users_as_superuser(client: AsyncClient, admin_token: str):
    response = await client.get(
        "/api/v1/users",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 200
    body = response.json()
    assert "items" in body
    assert "total" in body


@pytest.mark.asyncio
async def test_get_user_by_id_as_superuser(
    client: AsyncClient, admin_token: str, regular_user: User
):
    response = await client.get(
        f"/api/v1/users/{regular_user.id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 200
    assert response.json()["id"] == str(regular_user.id)


@pytest.mark.asyncio
async def test_get_user_not_found(client: AsyncClient, admin_token: str):
    import uuid
    response = await client.get(
        f"/api/v1/users/{uuid.uuid4()}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 404
