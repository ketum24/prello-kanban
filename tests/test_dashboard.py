import pytest
from datetime import datetime

from app.models import Board, Group, List, Task, User


async def create_user(db_session, username):
    from app.core.security import pw_hasher

    user = User(
        username=username,
        email=f"{username}@prello.com",
        hashed_password=pw_hasher("securepass123"),
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


async def seed_group(
    db_session,
    creator,
    name="Group",
    board_title="Board",
    list_title="List",
):
    group = Group(name=name, description="A team.", created_by_id=creator.id)
    db_session.add(group)
    await db_session.commit()
    await db_session.refresh(group)

    board = Board(title=board_title, group_id=group.id)
    db_session.add(board)
    await db_session.commit()
    await db_session.refresh(board)

    lst = List(title=list_title, board_id=board.id, position=0)
    db_session.add(lst)
    await db_session.commit()
    await db_session.refresh(lst)

    return group, board, lst


async def add_task(
    db_session,
    lst,
    author,
    assignee,
    title,
    due_date=None,
    completed_at=None,
    position=0,
):
    task = Task(
        title=title,
        description="Task description",
        list_id=lst.id,
        position=position,
        created_by=author.id,
        assigned_to_id=assignee.id if assignee else None,
        due_date=due_date,
        completed_at=completed_at,
    )
    db_session.add(task)
    await db_session.commit()
    await db_session.refresh(task)
    return task


@pytest.mark.asyncio
async def test_my_tasks_returns_only_callers_tasks(
    auth_client, registered_user, db_session
):
    other = await create_user(db_session, "other_user")
    _, _, caller_list = await seed_group(db_session, registered_user, "Caller Group")
    _, _, other_list = await seed_group(db_session, other, "Other Group")

    mine = await add_task(
        db_session, caller_list, registered_user, registered_user, "Mine"
    )
    await add_task(db_session, other_list, other, other, "Theirs")
    # Created by the caller but assigned to someone else: still not "my task".
    await add_task(db_session, caller_list, registered_user, other, "Delegated")

    response = await auth_client.get("/users/me/tasks")

    assert response.status_code == 200
    assert [task["id"] for task in response.json()] == [mine.id]


@pytest.mark.asyncio
async def test_my_tasks_context_fields_across_groups(
    auth_client, registered_user, db_session
):
    group_a, board_a, list_a = await seed_group(
        db_session,
        registered_user,
        name="Alpha Group",
        board_title="Roadmap",
        list_title="Doing",
    )
    group_b, board_b, list_b = await seed_group(
        db_session,
        registered_user,
        name="Beta Group",
        board_title="Backlog",
        list_title="Later",
    )
    task_a = await add_task(db_session, list_a, registered_user, registered_user, "Task A")
    task_b = await add_task(db_session, list_b, registered_user, registered_user, "Task B")

    response = await auth_client.get("/users/me/tasks")

    assert response.status_code == 200
    tasks = {task["id"]: task for task in response.json()}
    assert tasks[task_a.id] == {
        "id": task_a.id,
        "title": "Task A",
        "description": "Task description",
        "due_date": None,
        "completed_at": None,
        "group_id": group_a.id,
        "group_name": "Alpha Group",
        "board_id": board_a.id,
        "board_title": "Roadmap",
        "list_id": list_a.id,
        "list_title": "Doing",
    }
    assert tasks[task_b.id]["group_name"] == "Beta Group"
    assert tasks[task_b.id]["board_title"] == "Backlog"
    assert tasks[task_b.id]["list_title"] == "Later"


@pytest.mark.asyncio
async def test_my_tasks_excludes_completed(auth_client, registered_user, db_session):
    _, _, lst = await seed_group(db_session, registered_user)
    active = await add_task(
        db_session, lst, registered_user, registered_user, "Active task"
    )
    await add_task(
        db_session,
        lst,
        registered_user,
        registered_user,
        "Completed task",
        completed_at=datetime(2026, 1, 5),
    )

    response = await auth_client.get("/users/me/tasks")

    assert response.status_code == 200
    assert [task["id"] for task in response.json()] == [active.id]


@pytest.mark.asyncio
async def test_my_tasks_ordered_by_due_date_nulls_last(
    auth_client, registered_user, db_session
):
    _, _, lst = await seed_group(db_session, registered_user)
    await add_task(
        db_session,
        lst,
        registered_user,
        registered_user,
        "Late",
        due_date=datetime(2026, 2, 1),
        position=0,
    )
    await add_task(
        db_session,
        lst,
        registered_user,
        registered_user,
        "Zulu",
        position=1,
    )
    await add_task(
        db_session,
        lst,
        registered_user,
        registered_user,
        "Early",
        due_date=datetime(2026, 1, 1),
        position=2,
    )
    await add_task(
        db_session,
        lst,
        registered_user,
        registered_user,
        "Alpha",
        position=3,
    )

    response = await auth_client.get("/users/me/tasks")

    assert response.status_code == 200
    assert [task["title"] for task in response.json()] == [
        "Early",
        "Late",
        "Alpha",
        "Zulu",
    ]


@pytest.mark.asyncio
async def test_my_tasks_empty_returns_empty_list(auth_client):
    response = await auth_client.get("/users/me/tasks")

    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.asyncio
async def test_my_tasks_requires_authentication(client, registered_user):
    response = await client.get("/users/me/tasks")

    assert response.status_code == 401
