from datetime import datetime, timezone, timedelta

import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.config import settings
from app.dependencies import get_session_dep
from app.main import app
from app.models import Base
from app.security import create_access_token


# test engine fixture
@pytest_asyncio.fixture(scope="function", loop_scope="function")
async def test_engine():
    test_engine = create_async_engine(settings.test_db.connection_string)

    yield test_engine

    await test_engine.dispose()


# create and drop tables fixture
@pytest_asyncio.fixture(scope="function", loop_scope="function")
async def prepare_database(test_engine):
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    yield

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


# override get session fixture
@pytest_asyncio.fixture(scope="function", loop_scope="function")
async def db_session(test_engine, prepare_database):
    session_factory = async_sessionmaker(
        bind=test_engine,
        expire_on_commit=False,
    )

    async with session_factory() as session:
        yield session


# client fixture
@pytest_asyncio.fixture(scope="function", loop_scope="function")
async def client(db_session):
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_session_dep] = override_get_db

    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://localhost:8000",
    ) as c:
        yield c

    app.dependency_overrides.clear()


# user factory
@pytest_asyncio.fixture(scope="function", loop_scope="function")
async def user_factory(client):
    async def _create(email="user@example.com", password="string"):
        response = await client.post(
            "/auth/register",
            json={"email": email, "hashed_password": password},
        )
        assert response.status_code == 201, response.text
        reg = response.json()

        login = await client.post(
            "/auth/login",
            data={"username": email, "password": password},
        )
        assert login.status_code == 200, login.text
        token = login.json()["access_token"]

        return {
            "id": reg["id"],
            "email": email,
            "headers": {"Authorization": f"Bearer {token}"},
        }
    return _create


# task factory
@pytest_asyncio.fixture(scope="function", loop_scope="function")
async def task_factory(client):
    async def _create(
            user_data,
            title="string",
            description="string",
    ):
        response = await client.post(
            "/tasks",
            json={
                "title": title,
                "description": description,
                "owner_id": user_data["id"]
            },
            headers=user_data["headers"]
        )

        assert response.status_code == 201

        return response.json()

    return _create


# token fixture
@pytest_asyncio.fixture(scope="function", loop_scope="function")
async def test_token(user_factory):
    async def _create(
            expired = False,
    ):
        user = await user_factory()

        data = {"sub": user["email"]}
        expire_at = None

        if expired:
            expire_at = timedelta(seconds=-100)

        return {"Authorization": f"Bearer {create_access_token(data=data, expires_delta=expire_at)}"}


    return _create