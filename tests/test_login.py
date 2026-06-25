import pytest

@pytest.mark.asyncio
async def test_login_success(client, registered_user):
    # conftest içindeki registered_user fixture'ını kullandık
    login_data = {
        'username': "testuser",
        'password': "securepass123"
    }

    response = await client.post("/auth/login", data=login_data)

    assert response.status_code == 200
    assert "access_token" in response.json()