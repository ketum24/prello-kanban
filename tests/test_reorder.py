# list and task reordering testing
import pytest


@pytest.mark.asyncio
async def test_reorder_lists_success(auth_client, mock_group, mock_board, add_test_admin):
    lst_1 = {
        "title": "Foo",
        "board_id": mock_board.id
    }
    resp_1 = await auth_client.post(f"/boards/{mock_board.id}/lists", json=lst_1)
    assert resp_1.status_code == 201

    lst_2 = {
        "title": "Bar",
        "board_id": mock_board.id
    }
    resp_2 = await auth_client.post(f"/boards/{mock_board.id}/lists", json=lst_2)
    assert resp_2.status_code == 201

    resp_3 = await auth_client.get(f"/boards/{mock_board.id}/lists")
    current_order = []

    for lst in resp_3.json():
        for field, value in lst.items():
            if field == "title":
                current_order.append(value)
    print(str(current_order))

    # Lets swap list 1 and 2
    new_order = {
        "board_id": mock_board.id,
        "list_ids": [resp_2.json()["id"], resp_1.json()["id"]]
    }
    reorder_resp = await auth_client.post(f"/boards/{mock_board.id}/lists/reorder", json=new_order)
    assert reorder_resp.json() == {"status": "success", "message": "Reorder was successfull!"}
    print(reorder_resp.json())
    resp_4 = await auth_client.get(f"/boards/{mock_board.id}/lists")
    print(resp_4.json())

@pytest.mark.asyncio
async def test_reorder_tasks_success(auth_client, mock_group, mock_board, add_test_admin, mock_list, registered_user):
    
    tsk_1 = {
        "title": "Alpha", 
        "description": "This is important.",
        "list_id": mock_list.id,
        "created_by_id": registered_user.id
    }

    resp_1 = await auth_client.post(f"/lists/{mock_list.id}/tasks", json=tsk_1)
    assert resp_1.status_code == 201

    tsk_2 = {
        "title": "Bravo",
        "description": "This is also important.",
        "list_id": mock_list.id,
        "created_by_id": registered_user.id
    }

    resp_2 = await auth_client.post(f"/lists/{mock_list.id}/tasks", json=tsk_2)
    assert resp_2.status_code == 201

    resp_3 = await auth_client.get(f"/lists/{mock_list.id}/tasks")
    current_order = []

    for tsk in resp_3.json():
        for field, value in tsk.items():
            if field == "title":
                current_order.append(value)
    print(str(current_order))

    # Lets swap Task Alpha and Bravo
    new_order = {
        "list_id": mock_list.id,
        "target_list_id": mock_list.id, # reordering at current list
        "task_ids": [resp_2.json()["id"], resp_1.json()["id"]]
    }
    reorder_resp = await auth_client.post(f"/{mock_group.id}/tasks/reorder", json=new_order)
    assert reorder_resp.json() == {"status": "success", "message": "Reorder was successfull!"}
    print(reorder_resp.json())

    resp_4 = await auth_client.get(f"/lists/{mock_list.id}/tasks")
    print(resp_4.json())


@pytest.mark.asyncio
async def test_reorder_tasks_across_lists(auth_client, mock_group, mock_board, add_test_admin, mock_list, registered_user):
    target_resp = await auth_client.post(
        f"/boards/{mock_board.id}/lists",
        json={"title": "Target", "board_id": mock_board.id}
    )
    assert target_resp.status_code == 201
    target_id = target_resp.json()["id"]

    task_ids = []
    for title in ["Alpha", "Bravo", "Charlie"]:
        resp = await auth_client.post(
            f"/lists/{mock_list.id}/tasks",
            json={
                "title": title,
                "description": "Moved between lists.",
                "list_id": mock_list.id,
                "created_by_id": registered_user.id
            }
        )
        assert resp.status_code == 201
        task_ids.append(resp.json()["id"])

    # Move the middle task out of the source list.
    moved_id = task_ids[1]
    new_order = {
        "list_id": mock_list.id,
        "target_list_id": target_id,
        "task_ids": [moved_id]
    }
    reorder_resp = await auth_client.post(f"/{mock_group.id}/tasks/reorder", json=new_order)
    assert reorder_resp.status_code == 200

    target_tasks = (await auth_client.get(f"/lists/{target_id}/tasks")).json()
    assert [tsk["id"] for tsk in target_tasks] == [moved_id]
    assert target_tasks[0]["position"] == 0

    # The remaining source tasks must be renumbered without gaps.
    source_tasks = (await auth_client.get(f"/lists/{mock_list.id}/tasks")).json()
    source_tasks.sort(key=lambda tsk: tsk["position"])
    assert [tsk["id"] for tsk in source_tasks] == [task_ids[0], task_ids[2]]
    assert [tsk["position"] for tsk in source_tasks] == [0, 1]
    