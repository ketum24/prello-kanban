import pytest
from app.models import User
from app.core.security import pw_hasher


@pytest.mark.asyncio
async def test_create_group_success(client, db_session):
    # First register and log in a real user so created_by_id FK is valid
    register_payload = {
        "username": "group_owner",
        "email": "group_owner@prello.com",
        "password": "securepass123"
    }
    await client.post("/users/register", json=register_payload)

    login_payload = {"username": "group_owner", "password": "securepass123"}
    login_resp = await client.post("/auth/login", data=login_payload)
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    group_data = {
        "name": "Software Team 1",
        "description": "FastAPI R&D Team."
    }

    response = await client.post("/groups", json=group_data, headers=headers)

    assert response.status_code == 201
    data = response.json()
    assert data["name"] == group_data["name"]
    assert "id" in data
    assert data["boards"] == []


@pytest.mark.asyncio
async def test_create_group_unauthenticated(client):
    # Group endpoint requires auth — unauthenticated requests should be rejected
    incomplete_data = {"description": "Unnamed group"}
    response = await client.post("/groups", json=incomplete_data)

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_create_group_duplicate_name(client):
    # Register + login
    await client.post("/users/register", json={
        "username": "dup_group_owner",
        "email": "dup_group@prello.com",
        "password": "securepass123"
    })
    login_resp = await client.post("/auth/login", data={"username": "dup_group_owner", "password": "securepass123"})
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    group_data = {"name": "My Team", "description": "A team."}

    await client.post("/groups", json=group_data, headers=headers)  # first
    response = await client.post("/groups", json=group_data, headers=headers)  # duplicate

    assert response.status_code == 400
    assert "different" in response.json()["detail"]


@pytest.mark.asyncio
async def test_get_group_success(client, db_session):
    await client.post("/users/register", json={
        "username": "group_owner",
        "email": "group@prello.com",
        "password": "securepass123"
    })
    login_resp = await client.post("/auth/login", data={"username": "group_owner", "password": "securepass123"})
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    group_data = {"name": "My Team", "description": "A team."}

    response_1 = await client.post("/groups", json=group_data, headers=headers)
    print(response_1.json())

    group_id = response_1.json()["id"]

    response_2 = await client.get(f"/groups/{group_id}", headers=headers)

    assert response_2.status_code == 200
    assert response_2.json()["name"] == "My Team"
    assert response_2.json()["description"] == "A team."


@pytest.mark.asyncio
async def test_get_group_unauthorized(client, db_session):
    await client.post("/users/register", json={
        "username": "group_owner",
        "email": "group@prello.com",
        "password": "securepass123"
    })
    login_resp = await client.post("/auth/login", data={"username": "group_owner", "password": "securepass123"})
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    group_data = {"name": "My Team", "description": "A team."}

    response_1 = await client.post("/groups", json=group_data, headers=headers)
    print(response_1.json())

    # Invalid token
    group_id = response_1.json()["id"]
    headers_2 = {"Authorization": "Bearer invalid_token_here"}
    response_2 = await client.get(f"/groups/{group_id}", headers=headers_2)
    assert response_2.status_code == 401

    # No header
    response_3 = await client.get(f"/groups/{group_id}")
    assert response_3.status_code == 401

