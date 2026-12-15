import pytest
from datetime import datetime

from sqlalchemy import select

from app.models import Board, Group, GroupInvite, List, Member, Task, User
from app.core.security import pw_hasher


DAY = datetime(2026, 1, 1)


async def create_user(db_session, username):
    user = User(
        username=username,
        email=f"{username}@prello.com",
        hashed_password=pw_hasher("securepass123"),
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


async def seed_group(db_session, creator, name="Doomed Group"):
    group = Group(name=name, description="A team.", created_by_id=creator.id)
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

    return group, board, lst


async def add_member(db_session, group, user, role, joined_on):
    member = Member(
        group_id=group.id,
        user_id=user.id,
        role=role,
        joined_at=joined_on,
    )
    db_session.add(member)
    await db_session.commit()
    await db_session.refresh(member)
    return member


async def add_task(db_session, lst, author, assignee=None, position=0):
    task = Task(
        title="Some task",
        description="Task description",
        list_id=lst.id,
        position=position,
        created_by=author.id,
        assigned_to_id=assignee.id if assignee else None,
    )
    db_session.add(task)
    await db_session.commit()
    await db_session.refresh(task)
    return task


async def add_invite(db_session, group, creator, code="invite-code"):
    invite = GroupInvite(group_id=group.id, code=code, created_by=creator.id)
    db_session.add(invite)
    await db_session.commit()
    await db_session.refresh(invite)
    return invite


async def get_member(db_session, group_id, user_id):
    result = await db_session.execute(
        select(Member).where(Member.group_id == group_id, Member.user_id == user_id)
    )
    return result.scalars().first()


async def assert_group_children_gone(db_session, group, board, lst):
    assert await db_session.get(Group, group.id) is None
    assert await db_session.get(Board, board.id) is None
    assert await db_session.get(List, lst.id) is None
    result = await db_session.execute(select(Task).where(Task.list_id == lst.id))
    assert result.scalars().all() == []
    result = await db_session.execute(select(Member).where(Member.group_id == group.id))
    assert result.scalars().all() == []
    result = await db_session.execute(
        select(GroupInvite).where(GroupInvite.group_id == group.id)
    )
    assert result.scalars().all() == []


@pytest.mark.asyncio
async def test_delete_account_wipes_solo_group(auth_client, registered_user, db_session):
    group, board, lst = await seed_group(db_session, registered_user)
    await add_member(db_session, group, registered_user, "admin", DAY)
    task = await add_task(db_session, lst, registered_user, assignee=registered_user)
    invite = await add_invite(db_session, group, registered_user)

    response = await auth_client.delete("/users/me")

    assert response.status_code == 204
    assert response.content == b""
    await assert_group_children_gone(db_session, group, board, lst)
    assert await db_session.get(Task, task.id) is None
    assert await db_session.get(GroupInvite, invite.id) is None
    assert await db_session.get(User, registered_user.id) is None


@pytest.mark.asyncio
async def test_deleted_user_token_is_rejected(auth_client, db_session):
    response = await auth_client.delete("/users/me")

    assert response.status_code == 204
    me = await auth_client.get("/users/me")
    assert me.status_code == 401


@pytest.mark.asyncio
async def test_shared_group_creator_admin_transfers_and_promotes(
    auth_client, registered_user, db_session
):
    creator = registered_user
    oldest = await create_user(db_session, "oldest_member")
    newest = await create_user(db_session, "newest_member")

    group, board, lst = await seed_group(db_session, creator)
    await add_member(db_session, group, creator, "admin", DAY)
    await add_member(db_session, group, oldest, "member", datetime(2026, 1, 2))
    await add_member(db_session, group, newest, "viewer", datetime(2026, 1, 3))

    assigned = await add_task(db_session, lst, creator, assignee=creator, position=0)
    authored = await add_task(db_session, lst, creator, position=1)
    invite = await add_invite(db_session, group, creator)

    response = await auth_client.delete("/users/me")

    assert response.status_code == 204
    await db_session.refresh(group)
    assert group.created_by_id == oldest.id

    assert (await get_member(db_session, group.id, oldest.id)).role == "admin"
    assert (await get_member(db_session, group.id, newest.id)).role == "viewer"
    assert await get_member(db_session, group.id, creator.id) is None

    await db_session.refresh(assigned)
    assert assigned.assigned_to_id is None
    assert assigned.created_by is None
    await db_session.refresh(authored)
    assert authored.created_by is None
    assert await db_session.get(GroupInvite, invite.id) is None

    assert await db_session.get(Board, board.id) is not None
    assert await db_session.get(User, oldest.id) is not None
    assert await db_session.get(User, newest.id) is not None


@pytest.mark.asyncio
async def test_shared_group_with_co_admin_transfers_nothing(
    auth_client, registered_user, db_session
):
    creator = await create_user(db_session, "group_creator")
    co_admin = await create_user(db_session, "co_admin")
    member = await create_user(db_session, "plain_member")

    group, _, lst = await seed_group(db_session, creator)
    await add_member(db_session, group, creator, "admin", DAY)
    await add_member(db_session, group, registered_user, "admin", datetime(2026, 1, 2))
    await add_member(db_session, group, co_admin, "admin", datetime(2026, 1, 3))
    await add_member(db_session, group, member, "member", datetime(2026, 1, 4))

    assigned = await add_task(db_session, lst, registered_user, assignee=registered_user)
    invite = await add_invite(db_session, group, registered_user)

    response = await auth_client.delete("/users/me")

    assert response.status_code == 204
    await db_session.refresh(group)
    assert group.created_by_id == creator.id
    assert (await get_member(db_session, group.id, co_admin.id)).role == "admin"
    assert (await get_member(db_session, group.id, member.id)).role == "member"

    await db_session.refresh(assigned)
    assert assigned.assigned_to_id is None
    assert assigned.created_by is None
    assert await db_session.get(GroupInvite, invite.id) is None


@pytest.mark.asyncio
async def test_sole_admin_without_creator_transfers_only_promotion(
    auth_client, registered_user, db_session
):
    creator = await create_user(db_session, "group_creator")
    oldest = await create_user(db_session, "oldest_member")

    group, _, _ = await seed_group(db_session, creator)
    await add_member(db_session, group, creator, "member", datetime(2026, 1, 3))
    await add_member(db_session, group, registered_user, "admin", datetime(2026, 1, 2))
    await add_member(db_session, group, oldest, "member", DAY)

    response = await auth_client.delete("/users/me")

    assert response.status_code == 204
    await db_session.refresh(group)
    assert group.created_by_id == creator.id
    assert (await get_member(db_session, group.id, oldest.id)).role == "admin"
    assert (await get_member(db_session, group.id, creator.id)).role == "member"


@pytest.mark.asyncio
async def test_creator_admin_with_co_admins_transfers_to_oldest_admin(
    auth_client, registered_user, db_session
):
    creator = registered_user
    oldest_admin = await create_user(db_session, "oldest_admin")
    newer_admin = await create_user(db_session, "newer_admin")

    group, _, _ = await seed_group(db_session, creator)
    await add_member(db_session, group, creator, "admin", DAY)
    await add_member(db_session, group, oldest_admin, "admin", datetime(2026, 1, 2))
    await add_member(db_session, group, newer_admin, "admin", datetime(2026, 1, 3))

    response = await auth_client.delete("/users/me")

    assert response.status_code == 204
    await db_session.refresh(group)
    assert group.created_by_id == oldest_admin.id
    assert (await get_member(db_session, group.id, oldest_admin.id)).role == "admin"
    assert (await get_member(db_session, group.id, newer_admin.id)).role == "admin"


@pytest.mark.asyncio
async def test_promotion_tie_break_uses_lowest_user_id(
    auth_client, registered_user, db_session
):
    older_id = await create_user(db_session, "older_id")
    newer_id = await create_user(db_session, "newer_id")

    group, _, _ = await seed_group(db_session, registered_user)
    await add_member(db_session, group, registered_user, "admin", DAY)
    await add_member(db_session, group, older_id, "member", datetime(2026, 1, 2))
    await add_member(db_session, group, newer_id, "viewer", datetime(2026, 1, 2))

    response = await auth_client.delete("/users/me")

    assert response.status_code == 204
    assert older_id.id < newer_id.id
    assert (await get_member(db_session, group.id, older_id.id)).role == "admin"
    assert (await get_member(db_session, group.id, newer_id.id)).role == "viewer"


@pytest.mark.asyncio
async def test_creator_without_membership_still_transfers_provenance(
    auth_client, registered_user, db_session
):
    creator = registered_user
    admin = await create_user(db_session, "remaining_admin")

    group, _, _ = await seed_group(db_session, creator)
    await add_member(db_session, group, admin, "admin", DAY)

    response = await auth_client.delete("/users/me")

    assert response.status_code == 204
    await db_session.refresh(group)
    assert group.created_by_id == admin.id
    assert (await get_member(db_session, group.id, admin.id)).role == "admin"
    assert await get_member(db_session, group.id, creator.id) is None


@pytest.mark.asyncio
async def test_member_and_viewer_only_lose_membership(
    auth_client, registered_user, db_session
):
    creator = await create_user(db_session, "group_creator")
    viewer = await create_user(db_session, "viewer")

    group, _, lst = await seed_group(db_session, creator)
    await add_member(db_session, group, creator, "admin", DAY)
    await add_member(db_session, group, registered_user, "member", datetime(2026, 1, 2))
    await add_member(db_session, group, viewer, "viewer", datetime(2026, 1, 3))

    authored = await add_task(db_session, lst, registered_user)

    response = await auth_client.delete("/users/me")

    assert response.status_code == 204
    assert await get_member(db_session, group.id, registered_user.id) is None
    assert (await get_member(db_session, group.id, creator.id)).role == "admin"
    assert (await get_member(db_session, group.id, viewer.id)).role == "viewer"
    await db_session.refresh(group)
    assert group.created_by_id == creator.id
    await db_session.refresh(authored)
    assert authored.created_by is None


@pytest.mark.asyncio
async def test_delete_account_leaves_other_users_data_untouched(
    auth_client, registered_user, db_session
):
    other = await create_user(db_session, "other_user")
    group, _, lst = await seed_group(db_session, other, name="Other Group")
    await add_member(db_session, group, other, "admin", DAY)
    other_task = await add_task(db_session, lst, other, assignee=other)
    other_invite = await add_invite(db_session, group, other, code="other-invite")

    response = await auth_client.delete("/users/me")

    assert response.status_code == 204
    await db_session.refresh(other_task)
    assert other_task.created_by == other.id
    assert other_task.assigned_to_id == other.id
    assert await db_session.get(GroupInvite, other_invite.id) is not None
    assert await db_session.get(Group, group.id) is not None
    assert await db_session.get(User, other.id) is not None


@pytest.mark.asyncio
async def test_delete_account_requires_authentication(client, registered_user, db_session):
    response = await client.delete("/users/me")

    assert response.status_code == 401
    assert await db_session.get(User, registered_user.id) is not None


@pytest.mark.asyncio
async def test_there_is_no_delete_other_user_route(
    auth_client, registered_user, db_session
):
    other = await create_user(db_session, "other_user")

    response = await auth_client.delete(f"/users/{other.id}")

    assert response.status_code == 404
    assert await db_session.get(User, other.id) is not None
