import pytest
from app.models import Member
from app.schemas.member import GroupRole

@pytest.mark.asyncio
async def test_create_group_success(auth_client):
    # Giriş yapılmış auth_client sayesinde doğrudan isteğimizi atıyoruz
    group_data = {
        "name": "Software Team 1",
        "description": "FastAPI R&D Team."
    }
    response = await auth_client.post("/groups", json=group_data)

    assert response.status_code == 201
    data = response.json()
    assert data["name"] == group_data["name"]
    assert "id" in data
    assert data["boards"] == []

@pytest.mark.asyncio
async def test_create_group_unauthenticated(client):
    # Giriş yapılmamış normal client kullanıyoruz
    incomplete_data = {"description": "Unnamed group"}
    response = await client.post("/groups", json=incomplete_data)

    assert response.status_code == 401

@pytest.mark.asyncio
async def test_create_group_duplicate_name(auth_client):
    group_data = {"name": "My Team", "description": "A team."}

    await auth_client.post("/groups", json=group_data)  # İlk kayıt başarılı
    response = await auth_client.post("/groups", json=group_data)  # İkinci kayıt hata vermeli

    assert response.status_code == 400
    assert "different" in response.json()["detail"]

@pytest.mark.asyncio
async def test_get_group_success(auth_client):
    group_data = {"name": "My Team", "description": "A team."}

    response_1 = await auth_client.post("/groups", json=group_data)
    group_id = response_1.json()["id"]

    response_2 = await auth_client.get(f"/groups/{group_id}")

    assert response_2.status_code == 200
    assert response_2.json()["name"] == "My Team"
    assert response_2.json()["description"] == "A team."

@pytest.mark.asyncio
async def test_get_group_unauthorized(auth_client):
    group_data = {"name": "My Team", "description": "A team."}
    response_1 = await auth_client.post("/groups", json=group_data)
    group_id = response_1.json()["id"]

    # Yetkisiz işlem testi için header'ı bozuyoruz veya siliyoruz
    auth_client.headers.update({"Authorization": "Bearer invalid_token_here"})
    response_2 = await auth_client.get(f"/groups/{group_id}")
    assert response_2.status_code == 401


# test group update and delete!!!


@pytest.mark.asyncio
async def test_get_member_groups_success(auth_client):
    group_1 = {"name": "My Team", "description": "A team."}
    response_1 = await auth_client.post("/groups", json=group_1)
    assert response_1.status_code == 201

    group_2 = {"name": "Marketing", "description": "Great team."}
    response_2 = await auth_client.post("/groups", json=group_2)
    assert response_2.status_code == 201

    response_3 = await auth_client.get("/groups")
    assert response_3.status_code == 200
    groups_list = response_3.json()
    assert len(groups_list) == 2
    assert groups_list[0]["name"] == "My Team"
    assert groups_list[1]["name"] == "Marketing"

