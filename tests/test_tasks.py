import pytest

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
