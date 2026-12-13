import pytest
from sqlalchemy import func, select

from app.core.security import pw_hasher
from app.models import Member, Task, User


@pytest.fixture(scope="function")
async def other_user(db_session):
    user = User(
        username="otheruser",
        email="otheruser@prello.com",
        hashed_password=pw_hasher("securepass123")
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


async def login_as(client, username):
    login_resp = await client.post(
        "/auth/login",
        data={"username": username, "password": "securepass123"},
    )
    client.headers.update({"Authorization": f"Bearer {login_resp.json()['access_token']}"})


@pytest.fixture(scope="function")
async def add_test_member(mock_group, other_user, db_session):
    member = Member(group_id=mock_group.id, user_id=other_user.id, role="member")
    db_session.add(member)
    await db_session.commit()
    await db_session.refresh(member)
    return member


@pytest.fixture(scope="function")
async def add_test_viewer(mock_group, other_user, db_session):
    member = Member(group_id=mock_group.id, user_id=other_user.id, role="viewer")
    db_session.add(member)
    await db_session.commit()
    await db_session.refresh(member)
    return member


@pytest.fixture(scope="function")
async def mock_board(mock_group, add_test_admin, db_session):
    from app.models import Board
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
    from app.models import List
    lst = List(
        title="Mock List",
        board_id=mock_board.id,
        position=0
    )
    db_session.add(lst)
    await db_session.commit()
    await db_session.refresh(lst)
    return lst

@pytest.mark.asyncio
async def test_create_task_success(mock_group, mock_list, add_test_admin, auth_client, registered_user):
    task_data = {
        "title": "Test Task",
        "description": "Task description",
        "list_id": mock_list.id,
        "position": 0,
        "assigned_to_id": registered_user.id,
        "created_by_id": registered_user.id,
        "due_date": None
    }
    response = await auth_client.post(f"/lists/{mock_list.id}/tasks", json=task_data)
    assert response.status_code == 201
    assert response.json()["title"] == "Test Task"
    assert response.json()["list_id"] == mock_list.id

@pytest.mark.asyncio
async def test_get_list_tasks_success(mock_group, mock_list, add_test_admin, auth_client, registered_user):


    task_1 = {
        "title": "Task One",
        "description": "Another description",
        "list_id": mock_list.id,
        "assigned_to_id": registered_user.id,
        "created_by_id": registered_user.id,
        "due_date": None
    }
    resp_1 = await auth_client.post(f'/lists/{mock_list.id}/tasks', json=task_1)
    assert resp_1.status_code == 201

    task_2 = {
        "title": "Task Two",
        "description": "Another description",
        "list_id": mock_list.id,
        "assigned_to_id": registered_user.id,
        "created_by_id": registered_user.id,
        "due_date": None
    }
    resp_2 = await auth_client.post(f'/lists/{mock_list.id}/tasks', json=task_2)
    assert resp_2.status_code == 201

    resp_3 = await auth_client.get(f'/lists/{mock_list.id}/tasks')
    assert resp_3.status_code == 200
    print(resp_3.json())


@pytest.mark.asyncio
async def test_get_task_success(mock_group, mock_list, add_test_admin, auth_client, registered_user):
    # First create a task
    task_data = {
        "title": "Task to Get",
        "description": "Another description",
        "list_id": mock_list.id,
        "position": 1,
        "assigned_to_id": registered_user.id,
        "created_by_id": registered_user.id,
        "due_date": None
    }
    create_resp = await auth_client.post(f"/lists/{mock_list.id}/tasks", json=task_data)
    assert create_resp.status_code == 201
    task_id = create_resp.json()["id"]

    # Now retrieve it
    get_resp = await auth_client.get(f"/lists/{mock_list.id}/tasks/{task_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["title"] == "Task to Get"


@pytest.mark.asyncio 
async def test_patch_task_success(mock_group, mock_list, add_test_admin, auth_client, registered_user):
    task_data = {
        "title": "Task to patch",
        "description": "Another description",
        "list_id": mock_list.id,
        "position": 2,
        "assigned_to_id": registered_user.id,
        "created_by_id": registered_user.id,
        "due_date": None
    }
    create_resp = await auth_client.post(f"/lists/{mock_list.id}/tasks", json=task_data)
    assert create_resp.status_code == 201
    task_id = create_resp.json()["id"]

    new_data = {
        "title": "New Title",
        "description": "This description has been changed.",
        "position": 619
    }

    response = await auth_client.patch(f"/lists/{mock_list.id}/tasks/{task_id}", json=new_data)
    print(response.json())
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_create_task_with_member_assignee_succeeds(
    mock_group, mock_list, add_test_admin, add_test_member, other_user, auth_client
):
    task_data = {
        "title": "Assigned to member",
        "description": "Task description",
        "list_id": mock_list.id,
        "assigned_to_id": other_user.id,
    }

    response = await auth_client.post(f"/lists/{mock_list.id}/tasks", json=task_data)

    assert response.status_code == 201
    assert response.json()["assigned_to_id"] == other_user.id


@pytest.mark.asyncio
async def test_create_task_with_outsider_assignee_is_rejected(
    mock_group, mock_list, add_test_admin, other_user, auth_client, db_session
):
    task_data = {
        "title": "Assigned to outsider",
        "description": "Task description",
        "list_id": mock_list.id,
        "assigned_to_id": other_user.id,
    }

    response = await auth_client.post(f"/lists/{mock_list.id}/tasks", json=task_data)

    assert response.status_code == 400
    assert response.json()["detail"] == "Assignee must be a member of this group."
    result = await db_session.execute(select(func.count()).select_from(Task))
    assert result.scalar() == 0


@pytest.mark.asyncio
async def test_patch_task_to_outsider_assignee_is_rejected(
    mock_group, mock_list, add_test_admin, other_user, auth_client, registered_user
):
    task_data = {
        "title": "Task to reassign",
        "description": "Task description",
        "list_id": mock_list.id,
        "assigned_to_id": registered_user.id,
    }
    create_resp = await auth_client.post(f"/lists/{mock_list.id}/tasks", json=task_data)
    assert create_resp.status_code == 201
    task_id = create_resp.json()["id"]

    response = await auth_client.patch(
        f"/lists/{mock_list.id}/tasks/{task_id}",
        json={"assigned_to_id": other_user.id},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Assignee must be a member of this group."

    get_resp = await auth_client.get(f"/lists/{mock_list.id}/tasks/{task_id}")
    assert get_resp.json()["assigned_to_id"] == registered_user.id


@pytest.mark.asyncio
async def test_patch_task_assignee_to_member_and_back_to_null(
    mock_group, mock_list, add_test_admin, add_test_member, other_user, auth_client
):
    task_data = {
        "title": "Task to reassign",
        "description": "Task description",
        "list_id": mock_list.id,
        "assigned_to_id": None,
    }
    create_resp = await auth_client.post(f"/lists/{mock_list.id}/tasks", json=task_data)
    assert create_resp.status_code == 201
    task_id = create_resp.json()["id"]

    assign_resp = await auth_client.patch(
        f"/lists/{mock_list.id}/tasks/{task_id}",
        json={"assigned_to_id": other_user.id},
    )
    assert assign_resp.status_code == 200
    assert assign_resp.json()["assigned_to_id"] == other_user.id

    clear_resp = await auth_client.patch(
        f"/lists/{mock_list.id}/tasks/{task_id}",
        json={"assigned_to_id": None},
    )
    assert clear_resp.status_code == 200
    assert clear_resp.json()["assigned_to_id"] is None


@pytest.mark.asyncio
async def test_member_editor_can_create_assigned_task(
    mock_group, mock_list, add_test_admin, other_user, db_session, auth_client
):
    db_session.add(Member(group_id=mock_group.id, user_id=other_user.id, role="member"))
    await db_session.commit()
    await login_as(auth_client, "otheruser")

    task_data = {
        "title": "Assigned by member",
        "description": "Task description",
        "list_id": mock_list.id,
        "assigned_to_id": other_user.id,
    }

    response = await auth_client.post(f"/lists/{mock_list.id}/tasks", json=task_data)

    assert response.status_code == 201
    assert response.json()["assigned_to_id"] == other_user.id


@pytest.mark.asyncio
async def test_viewer_cannot_change_assignee(
    mock_group, mock_list, add_test_admin, add_test_viewer, other_user, auth_client, registered_user
):
    task_data = {
        "title": "Task to reassign",
        "description": "Task description",
        "list_id": mock_list.id,
        "assigned_to_id": registered_user.id,
    }
    create_resp = await auth_client.post(f"/lists/{mock_list.id}/tasks", json=task_data)
    assert create_resp.status_code == 201
    task_id = create_resp.json()["id"]

    await login_as(auth_client, "otheruser")

    response = await auth_client.patch(
        f"/lists/{mock_list.id}/tasks/{task_id}",
        json={"assigned_to_id": registered_user.id},
    )

    # Pre-existing 401-vs-403 quirk, tracked separately (see spec non-goals).
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_patch_task_assignee_to_viewer_succeeds(
    mock_group, mock_list, add_test_admin, add_test_viewer, other_user, auth_client
):
    task_data = {
        "title": "Task to reassign",
        "description": "Task description",
        "list_id": mock_list.id,
        "assigned_to_id": None,
    }
    create_resp = await auth_client.post(f"/lists/{mock_list.id}/tasks", json=task_data)
    assert create_resp.status_code == 201
    task_id = create_resp.json()["id"]

    response = await auth_client.patch(
        f"/lists/{mock_list.id}/tasks/{task_id}",
        json={"assigned_to_id": other_user.id},
    )

    assert response.status_code == 200
    assert response.json()["assigned_to_id"] == other_user.id


@pytest.mark.asyncio
async def test_viewer_can_be_assignee(
    mock_group, mock_list, add_test_admin, add_test_viewer, other_user, auth_client
):
    task_data = {
        "title": "Assigned to viewer",
        "description": "Task description",
        "list_id": mock_list.id,
        "assigned_to_id": other_user.id,
    }

    response = await auth_client.post(f"/lists/{mock_list.id}/tasks", json=task_data)

    assert response.status_code == 201
    assert response.json()["assigned_to_id"] == other_user.id
