import pytest 

@pytest.mark.asyncio
async def test_create_board_success(mock_group, add_test_admin, auth_client):
    board_data = {
        "title": "Test Board",
        "group_id": mock_group.id
    }

    response = await auth_client.post(f"/groups/{mock_group.id}/boards", json=board_data)
    assert response.status_code == 201


@pytest.mark.asyncio
async def test_get_board_success(mock_group, add_test_admin, auth_client):
    # First create a board
    board_data = {
        "title": "Board to Get",
        "group_id": mock_group.id
    }
    create_resp = await auth_client.post(f"/groups/{mock_group.id}/boards", json=board_data)
    assert create_resp.status_code == 201
    board_id = create_resp.json()["id"]

    # Now retrieve it
    get_resp = await auth_client.get(f"/groups/{mock_group.id}/boards/{board_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["title"] == "Board to Get"


