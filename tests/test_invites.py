import pytest


@pytest.mark.asyncio
async def test_create_invite_link_success(auth_client, mock_group, add_test_admin):
    response = await auth_client.post(f"/groups/{mock_group.id}/invites")
    assert response.status_code == 201


# write fail test.
# invite max use limit test to be written, also improve the invite link generator route!!


@pytest.mark.asyncio
async def test_accept_invite_success(auth_client_2, db_session, mock_group, mock_invite):


    code = mock_invite.code

    response = await auth_client_2.post(f"/invite/{code}")

    assert response.status_code == 200 # accepted status code.
    assert response.json()["group_id"] == mock_group.id
    # check user id?
