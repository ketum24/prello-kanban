import pytest
from app.main import app
from app.api.routes import users
from app.core.db import get_db
from sqlalchemy.orm import Session


@pytest.mark.asyncio
async def test_create_user_success(client):
    payload = {
        'username': "Prello_User",
        'email': "user@prello.com",
        'password': "secure_password_123"
    }

    response = await client.post("/register", json=payload)

    assert response.status_code == 201
    assert response.json()["username"] == "Prello_User"


@pytest.mark.asyncio
async def test_create_user_already_exists(client):
    payload = {
        'username': "duplicate_user",
        'email': "dup@prello.com",
        'password': "secure_password_123"
    }

    await client.post("/register", json=payload) # first register

    response = await client.post("register", json=payload) # duplicated register

    assert response.status_code == 400
    assert response.json()["detail"] == "Username is already taken"


# COPY THIS AND USE IT ON OTHER ENDPOINT/ROUTE TESTS!