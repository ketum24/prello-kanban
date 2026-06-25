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
    await client.post("/users/register", json=payload)
    response = await client.post("/users/register", json=payload)

    assert response.status_code == 400
    assert response.json()["detail"] == "Username is already taken"

@pytest.mark.asyncio
async def test_get_current_user_success(auth_client):
    # auth_client zaten giriş yaptığı için direkt /users/me'ye gidebiliriz
    response = await auth_client.get("/users/me")

    assert response.status_code == 200
    assert response.json()["username"] == "testuser"
    assert response.json()["email"] == "testuser@prello.com"

@pytest.mark.asyncio
async def test_get_current_user_unauthorized(client):
    # Giriş yapmamış client ile istek atıyoruz
    response = await client.get("/users/me")
    assert response.status_code == 401