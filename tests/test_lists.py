import pytest

@pytest.mark.asyncio
async def test_create_list_success(mock_group, mock_board, add_test_admin, auth_client):
    list_data = {
        "title": "Test List",
        "board_id": mock_board.id,
        "position": 0
    }
    response = await auth_client.post(f"/boards/{mock_board.id}/lists", json=list_data)
    assert response.status_code == 201
    assert response.json()["title"] == "Test List"
    assert response.json()["board_id"] == mock_board.id

@pytest.mark.asyncio
async def test_get_list_success(mock_group, mock_board, add_test_admin, auth_client):
    # First create a list
    list_data = {
        "title": "List to Get",
        "board_id": mock_board.id,
        "position": 1
    }
    create_resp = await auth_client.post(f"/boards/{mock_board.id}/lists", json=list_data)
    assert create_resp.status_code == 201
    list_id = create_resp.json()["id"]

    # Now retrieve it
    get_resp = await auth_client.get(f"/boards/{mock_board.id}/lists/{list_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["title"] == "List to Get"

@pytest.mark.asyncio
async def test_get_board_lists_success(mock_group, mock_board, add_test_admin, auth_client):
    lst_1 = {
        "title": "List 1",
        "board_id": mock_board.id,
        "position": 0
    }
    resp_1 = await auth_client.post(f"/boards/{mock_board.id}/lists", json=lst_1)
    assert resp_1.status_code == 201

    lst_2 = {
        "title": "List 2",
        "board_id": mock_board.id,
        "position": 1
    }
    resp_2 = await auth_client.post(f"/boards/{mock_board.id}/lists", json=lst_2)
    assert resp_2.status_code == 201

    resp_3 = await auth_client.get(f"/boards/{mock_board.id}/lists")
    assert resp_3.status_code == 200
    print(resp_3.json())
