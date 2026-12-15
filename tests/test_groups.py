import pytest
from sqlalchemy import select

from app.models import Board, Group, GroupInvite, List, Member, Task
from app.schemas.member import GroupRole


async def seed_group(db_session, admin_user, name):
    group = Group(name=name, description="A team.", created_by_id=admin_user.id)
    db_session.add(group)
    await db_session.commit()
    await db_session.refresh(group)

    board = Board(title="Board", group_id=group.id)
    db_session.add(board)
    await db_session.commit()
    await db_session.refresh(board)

    lst = List(title="List", board_id=board.id, position=0)
    db_session.add(lst)
    await db_session.commit()
    await db_session.refresh(lst)

    task = Task(
        title="Task to delete",
        description="Task description",
        list_id=lst.id,
        position=0,
        created_by=admin_user.id,
    )
    db_session.add(task)
    await db_session.commit()
    await db_session.refresh(task)

    invite = GroupInvite(
        group_id=group.id,
        code=f"invite-{name.lower().replace(' ', '-')}",
        created_by=admin_user.id,
    )
    membership = Member(group_id=group.id, user_id=admin_user.id, role="admin")
    db_session.add_all([invite, membership])
    await db_session.commit()
    await db_session.refresh(invite)

    return {
        "group_id": group.id,
        "board_id": board.id,
        "list_id": lst.id,
        "task_id": task.id,
        "invite_id": invite.id,
    }


async def assert_group_children_gone(db_session, seeded):
    assert await db_session.get(Group, seeded["group_id"]) is None
    assert await db_session.get(Board, seeded["board_id"]) is None
    assert await db_session.get(List, seeded["list_id"]) is None
    assert await db_session.get(Task, seeded["task_id"]) is None
    assert await db_session.get(GroupInvite, seeded["invite_id"]) is None

    members = await db_session.execute(
        select(Member).where(Member.group_id == seeded["group_id"])
    )
    assert members.scalars().all() == []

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


@pytest.mark.asyncio
async def test_delete_group_as_admin_removes_all_children(
    registered_user, auth_client, db_session
):
    seeded = await seed_group(db_session, registered_user, "Doomed Group")

    response = await auth_client.delete(f"/groups/{seeded['group_id']}")

    assert response.status_code == 204
    assert response.content == b""
    await assert_group_children_gone(db_session, seeded)


@pytest.mark.asyncio
async def test_delete_group_as_member_is_forbidden(
    registered_user, auth_client_2, db_session
):
    seeded = await seed_group(db_session, registered_user, "Member Group")
    me = await auth_client_2.get("/users/me")
    db_session.add(
        Member(group_id=seeded["group_id"], user_id=me.json()["id"], role="member")
    )
    await db_session.commit()

    response = await auth_client_2.delete(f"/groups/{seeded['group_id']}")

    assert response.status_code == 403
    assert await db_session.get(Group, seeded["group_id"]) is not None


@pytest.mark.asyncio
async def test_delete_group_as_viewer_is_forbidden(
    registered_user, auth_client_2, db_session
):
    seeded = await seed_group(db_session, registered_user, "Viewer Group")
    me = await auth_client_2.get("/users/me")
    db_session.add(
        Member(group_id=seeded["group_id"], user_id=me.json()["id"], role="viewer")
    )
    await db_session.commit()

    response = await auth_client_2.delete(f"/groups/{seeded['group_id']}")

    assert response.status_code == 403
    assert await db_session.get(Group, seeded["group_id"]) is not None


@pytest.mark.asyncio
async def test_delete_group_as_non_member_is_forbidden(
    registered_user, auth_client_2, db_session
):
    seeded = await seed_group(db_session, registered_user, "Private Group")

    response = await auth_client_2.delete(f"/groups/{seeded['group_id']}")

    assert response.status_code == 403
    assert await db_session.get(Group, seeded["group_id"]) is not None


@pytest.mark.asyncio
async def test_delete_unknown_group_returns_404(auth_client):
    response = await auth_client.delete("/groups/999999")

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_group_leaves_other_groups_untouched(
    registered_user, auth_client, db_session
):
    doomed = await seed_group(db_session, registered_user, "Delete Me")
    survivor = await seed_group(db_session, registered_user, "Keep Me")

    response = await auth_client.delete(f"/groups/{doomed['group_id']}")

    assert response.status_code == 204
    await assert_group_children_gone(db_session, doomed)
    assert await db_session.get(Group, survivor["group_id"]) is not None
    assert await db_session.get(Board, survivor["board_id"]) is not None
    assert await db_session.get(List, survivor["list_id"]) is not None
    assert await db_session.get(Task, survivor["task_id"]) is not None
    assert await db_session.get(GroupInvite, survivor["invite_id"]) is not None


@pytest.mark.asyncio
async def test_delete_group_requires_authentication(
    registered_user, client, db_session
):
    seeded = await seed_group(db_session, registered_user, "Protected Group")

    response = await client.delete(f"/groups/{seeded['group_id']}")

    assert response.status_code == 401
    assert await db_session.get(Group, seeded["group_id"]) is not None

