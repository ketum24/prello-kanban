import pytest 

@pytest.mark.asyncio
async def test_create_board_success(mock_group, add_test_admin, auth_client):
    board_data = {
        "title": "Test Board",
        "group_id": mock_group.id
    }

    response = await auth_client.post(f"/groups/{mock_group.id}/boards", json=board_data)
    assert response.status_code == 201

