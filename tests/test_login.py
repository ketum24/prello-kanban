import pytest
from app.models import User
from app.core.security import pw_hasher

@pytest.fixture
async def test_user(db_session):
    user = User(
        username="testuser",
        email="testuser@email.com",
        hashed_password=pw_hasher("secretpassword")
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user

@pytest.mark.asyncio
async def test_login_success(client, test_user):
    login_data = {
        'username': "testuser",
        'password': "secretpassword"
    }

    response = await client.post("/auth/login", data=login_data)

    assert response.status_code == 200
    assert "access_token" in response.json()