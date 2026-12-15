import pytest

from app.models import List, Member, Task


async def create_task_in(auth_client, list_id, title):
    response = await auth_client.post(
        f"/lists/{list_id}/tasks",
        json={
            "title": title,
            "description": "Task description",
            "list_id": list_id,
        },
    )
    assert response.status_code == 201
    return response.json()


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


@pytest.mark.asyncio
async def test_delete_list_as_admin_removes_its_tasks(
    mock_group, mock_board, mock_list, add_test_admin, auth_client, db_session
):
    sibling = List(title="Sibling List", board_id=mock_board.id, position=2)
    db_session.add(sibling)
    await db_session.commit()
    await db_session.refresh(sibling)

    task = await create_task_in(auth_client, mock_list.id, "Task to delete")
    sibling_task = await create_task_in(auth_client, sibling.id, "Task to keep")

    response = await auth_client.delete(f"/boards/{mock_board.id}/lists/{mock_list.id}")

    assert response.status_code == 204
    assert response.content == b""
    assert await db_session.get(List, mock_list.id) is None
    assert await db_session.get(Task, task["id"]) is None
    assert await db_session.get(List, sibling.id) is not None
    assert await db_session.get(Task, sibling_task["id"]) is not None


@pytest.mark.asyncio
async def test_delete_list_as_member_is_forbidden(
    mock_group, mock_board, mock_list, add_test_admin, auth_client_2, db_session
):
    me = await auth_client_2.get("/users/me")
    db_session.add(Member(group_id=mock_group.id, user_id=me.json()["id"], role="member"))
    await db_session.commit()

    response = await auth_client_2.delete(f"/boards/{mock_board.id}/lists/{mock_list.id}")

    assert response.status_code == 403
    assert await db_session.get(List, mock_list.id) is not None


@pytest.mark.asyncio
async def test_delete_list_as_viewer_is_forbidden(
    mock_group, mock_board, mock_list, add_test_admin, auth_client_2, db_session
):
    me = await auth_client_2.get("/users/me")
    db_session.add(Member(group_id=mock_group.id, user_id=me.json()["id"], role="viewer"))
    await db_session.commit()

    response = await auth_client_2.delete(f"/boards/{mock_board.id}/lists/{mock_list.id}")

    assert response.status_code == 403
    assert await db_session.get(List, mock_list.id) is not None


@pytest.mark.asyncio
async def test_delete_list_as_non_member_is_forbidden(
    mock_board, mock_list, add_test_admin, auth_client_2, db_session
):
    response = await auth_client_2.delete(f"/boards/{mock_board.id}/lists/{mock_list.id}")

    assert response.status_code == 403
    assert await db_session.get(List, mock_list.id) is not None


@pytest.mark.asyncio
async def test_delete_unknown_list_returns_404(
    mock_group, mock_board, add_test_admin, auth_client, db_session
):
    response = await auth_client.delete(f"/boards/{mock_board.id}/lists/999999")

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_list_on_unknown_board_returns_404(
    mock_group, mock_list, add_test_admin, auth_client, db_session
):
    response = await auth_client.delete(f"/boards/999999/lists/{mock_list.id}")

    assert response.status_code == 404
    assert await db_session.get(List, mock_list.id) is not None


@pytest.mark.asyncio
async def test_delete_list_requires_authentication(
    mock_group, mock_board, mock_list, add_test_admin, client, db_session
):
    response = await client.delete(f"/boards/{mock_board.id}/lists/{mock_list.id}")

    assert response.status_code == 401
    assert await db_session.get(List, mock_list.id) is not None
