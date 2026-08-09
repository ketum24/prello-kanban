import pytest
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from httpx import AsyncClient, ASGITransport # HTTP requests

from app.main import app
from app.core.db import Base, get_db 
from app.models import User, Group, Member, GroupInvite
from app.core.security import pw_hasher, generate_url_code

DATABASE_URL = "sqlite+aiosqlite:///:memory:"

engine = create_async_engine(DATABASE_URL, connect_args={"check_same_thread": False}) # to create db and interact with it
TestingSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False) # async sessions for clients

@pytest.fixture(scope="function", autouse=True) # automatically runs before each test, no need to call.
async def setup_database():
    async with engine.begin() as conn: # run the engine
        await conn.run_sync(Base.metadata.create_all) # create empty tables 
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all) # when the test is done drop the tables and clear db


@pytest.fixture(scope="function") # needs to be called as argument to run. like some sort of dependency.
async def db_session():
    async with TestingSessionLocal() as session: # calling our session
        yield session


@pytest.fixture(scope="function")
async def client(db_session): 
    async def _override_get_db(): # yields db_session for the client
        try:
            yield db_session
        finally:
            pass
    app.dependency_overrides[get_db] = _override_get_db # overrides the dependency in our main app code.
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test/api") as ac: # Enables HTTP requests/methods.
        yield ac
    app.dependency_overrides.clear()

# --- YENİ EKLENEN FIXTURE'LAR ---

# CREATING TEST USER ACCOUNT 
@pytest.fixture(scope="function")
async def registered_user(db_session):
    """Veritabanında doğrudan test kullanıcısı oluşturur."""
    user = User(
        username="testuser",
        email="testuser@prello.com",
        hashed_password=pw_hasher("securepass123")
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user

# AUTHENTICATING TEST USER
@pytest.fixture(scope="function")
async def auth_client(client, registered_user):
    """Sisteme giriş yapmış ve token'ı hazır HTTP istemcisi döner."""
    login_payload = {"username": "testuser", "password": "securepass123"}
    login_resp = await client.post("/auth/login", data=login_payload)
    token = login_resp.json()["access_token"]
    
    # İstemcinin tüm isteklerine varsayılan olarak Authorization başlığı ekliyoruz
    client.headers.update({"Authorization": f"Bearer {token}"})
    return client


# CREATING TEST GROUP
@pytest.fixture(scope="function")
async def mock_group(registered_user, db_session):
    group = Group(
        name = "Mock Group",
        description = "For testing purposes only.",
        created_by_id = "testuser"
    )
    db_session.add(group)
    await db_session.commit()
    await db_session.refresh(group)
    return group


# FAKE MEMBERSHIP
@pytest.fixture(scope="function")
async def add_test_admin(mock_group, registered_user, db_session):
    member = Member(
        group_id = mock_group.id,
        user_id = registered_user.id,
        role = "admin"
    )
    db_session.add(member)
    await db_session.commit()
    await db_session.refresh(member)
    return member


# Mock Invite
@pytest.fixture(scope="function")
async def mock_code():
    code = generate_url_code()
    return code 


@pytest.fixture(scope="function")
async def mock_invite(mock_group, add_test_admin, mock_code, db_session):
    invite = GroupInvite(
        code = mock_code,
        group_id = mock_group.id,
        created_by = add_test_admin.user_id
    )

    db_session.add(invite)
    await db_session.commit()
    await db_session.refresh(invite)
    return invite


@pytest.fixture(scope="function")
async def auth_client_2(client, db_session):
    # create testuser_2
    user = User(
        username="testuser_2",
        email="testuser_2@prello.com",
        hashed_password=pw_hasher("securepass123")
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    # authenticate testuser_2
    login_payload = {"username": "testuser_2", "password": "securepass123"}
    login_resp = await client.post("/auth/login", data=login_payload)
    token = login_resp.json()["access_token"]
    
    client.headers.update({"Authorization": f"Bearer {token}"})
    return client


# MOCK BOARD, MOCK LIST, MOCK TEST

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
async def mock_list(mock_group, add_test_admin, mock_board, db_session):
    from app.models import List
    list = List(
        title="Naughty List",
        board_id=mock_board.id,
        position=1
    )
    db_session.add(list)
    await db_session.commit()
    await db_session.refresh(list)
    return list