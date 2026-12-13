import pytest
from app.models import Board, List as ListModel, Member

@pytest.fixture(scope="function")
async def mock_board(mock_group, add_test_admin, db_session):
    board = Board(
        title="Mock Board",
        group_id=mock_group.id
    )
    db_session.add(board)
    await db_session.commit()
    await db_session.refresh(board)
    return board

@pytest.fixture(scope="function")
async def mock_list(mock_board, db_session):
    lst = ListModel(
        title="Mock List",
        board_id=mock_board.id,
        position=0
    )
    db_session.add(lst)
    await db_session.commit()
    await db_session.refresh(lst)
    return lst

@pytest.mark.asyncio
async def test_get_group_roster_success(mock_group, add_test_admin, auth_client, registered_user):
    response = await auth_client.get(f"/groups/{mock_group.id}/members")

    assert response.status_code == 200
    roster = response.json()
    assert len(roster) == 1
    assert roster[0]["user_id"] == registered_user.id
    assert roster[0]["username"] == "testuser"
    assert roster[0]["role"] == "admin"
    assert "email" not in roster[0]


@pytest.mark.asyncio
async def test_viewer_can_read_roster(mock_group, add_test_admin, auth_client_2, db_session):
    me_response = await auth_client_2.get("/users/me")
    viewer_id = me_response.json()["id"]

    db_session.add(Member(group_id=mock_group.id, user_id=viewer_id, role="viewer"))
    await db_session.commit()

    response = await auth_client_2.get(f"/groups/{mock_group.id}/members")

    assert response.status_code == 200
    roster = response.json()
    assert [member["user_id"] for member in roster] == [add_test_admin.user_id, viewer_id]
    assert [member["role"] for member in roster] == ["admin", "viewer"]


@pytest.mark.asyncio
async def test_non_member_cannot_read_roster(mock_group, auth_client_2):
    response = await auth_client_2.get(f"/groups/{mock_group.id}/members")

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_roster_missing_group_returns_404(auth_client):
    response = await auth_client.get("/groups/999999/members")

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_roster_requires_authentication(client):
    response = await client.get("/groups/1/members")

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_member_tasks_success(mock_group, mock_list, add_test_admin, auth_client, registered_user):
    task_data = {
        "title": "Member Task 1",
        "description": "Task description 1",
        "list_id": mock_list.id,
        "position": 0,
        "assigned_to_id": registered_user.id,
        "created_by_id": registered_user.id,
        "due_date": None
    }
    create_resp = await auth_client.post(f"/lists/{mock_list.id}/tasks", json=task_data)
    assert create_resp.status_code == 201

    resp = await auth_client.get(f"/groups/{mock_group.id}/members/{registered_user.id}/tasks")
    assert resp.status_code == 200
    tasks = resp.json()
    assert isinstance(tasks, list)
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Member Task 1"
    assert tasks[0]["assigned_to_id"] == registered_user.id
