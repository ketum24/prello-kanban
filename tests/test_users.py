import pytest


@pytest.mark.asyncio
async def test_create_user_success(client):
    payload = {
        'username': "Prello_User",
        'email': "user@prello.com",
        'password': "secure_password_123"
    }

    response = await client.post("/users/register", json=payload)

    assert response.status_code == 201
    assert response.json()["username"] == "Prello_User"


@pytest.mark.asyncio
async def test_create_user_already_exists(client):
    payload = {
        'username': "duplicate_user",
        'email': "dup@prello.com",
        'password': "secure_password_123"
    }

    await client.post("/users/register", json=payload) # first register

    response = await client.post("/users/register", json=payload) # duplicated register

    assert response.status_code == 400
    assert response.json()["detail"] == "Username is already taken"


@pytest.mark.asyncio
async def test_get_current_user_success(client, db_session):
    payload = {
        'username': "testuser_me",
        'email': "me@prello.com",
        'password': "secure_password_123"
    }

    await client.post("/users/register", json=payload) 

    login_payload = {
        'username': "testuser_me",
        'password': "secure_password_123"
    }
    login_response = await client.post("/auth/login", data=login_payload)
    token = login_response.json()["access_token"]

    headers = {"Authorization": f"Bearer {token}"}
    response = await client.get("/users/me", headers=headers)

    assert response.status_code == 200
    assert response.json()["username"] == "testuser_me"
    assert response.json()["email"] == "me@prello.com"


@pytest.mark.asyncio
async def test_get_current_user_unauthorized(client):
    # No auth header
    response = await client.get("/users/me")
    assert response.status_code == 401

    # Invalid auth header token format
    headers = {"Authorization": "Bearer invalid_token_here"}
    response = await client.get("/users/me", headers=headers)
    assert response.status_code == 401