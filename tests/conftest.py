import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
import os
import asyncio

from app.db.database import Base, get_db
from app.main import app

TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL", 
    "postgresql+asyncpg://grants_user:grants_password@127.0.0.1:5444/grants_svc"
)

# We use the same DB for testing here, but in reality you'd want a separate test DB.
# For simplicity of the assignment and docker-compose we'll just run tests against it
# but ensure we don't break things. Let's just create an engine.
engine = create_async_engine(TEST_DATABASE_URL, echo=False)

@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for each test case."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest_asyncio.fixture(scope="session")
async def setup_database():
    from sqlalchemy import text
    async with engine.begin() as conn:
        await conn.execute(text("CREATE SCHEMA IF NOT EXISTS grants_svc;"))
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
        
        # Seed Data
        await conn.execute(text("INSERT INTO grants_svc.users (id, name) VALUES ('00000000-0000-0000-0000-000000000001', 'Alice') ON CONFLICT DO NOTHING"))
        await conn.execute(text("INSERT INTO grants_svc.users (id, name) VALUES ('00000000-0000-0000-0000-000000000002', 'Bob') ON CONFLICT DO NOTHING"))
        await conn.execute(text("INSERT INTO grants_svc.users (id, name) VALUES ('00000000-0000-0000-0000-000000000003', 'Carol') ON CONFLICT DO NOTHING"))
        
        await conn.execute(text("INSERT INTO grants_svc.documents (id, name) VALUES ('11111111-1111-1111-1111-111111111111', 'Q1 Report') ON CONFLICT DO NOTHING"))
        await conn.execute(text("INSERT INTO grants_svc.documents (id, name) VALUES ('11111111-1111-1111-1111-111111111112', 'Product Roadmap') ON CONFLICT DO NOTHING"))
        await conn.execute(text("INSERT INTO grants_svc.documents (id, name) VALUES ('11111111-1111-1111-1111-111111111113', 'Budget 2026') ON CONFLICT DO NOTHING"))
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest_asyncio.fixture
async def db_session(setup_database):
    test_engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    TestSession = async_sessionmaker(test_engine, expire_on_commit=False)
    async with TestSession() as session:
        yield session
    await test_engine.dispose()

@pytest_asyncio.fixture
async def async_client(db_session):
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
    app.dependency_overrides.clear()
