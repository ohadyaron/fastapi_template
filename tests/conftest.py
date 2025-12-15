# tests/conftest.py
import os

# Set test environment before any app imports
os.environ["ENVIRONMENT"] = "test"

# noqa: E402 - imports after environment setup
from collections.abc import AsyncGenerator  # noqa: E402

import pytest  # noqa: E402
from httpx import AsyncClient  # noqa: E402
from sqlalchemy.ext.asyncio import AsyncSession  # noqa: E402

from app.core.database import AsyncSessionLocal, Base, engine, get_db_session  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(scope="function")
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """Provides an isolated database session for each test."""
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Create session
    async with AsyncSessionLocal() as session:

        async def override_get_db_session():
            yield session

        app.dependency_overrides[get_db_session] = override_get_db_session
        yield session

    # Drop tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    app.dependency_overrides.clear()


@pytest.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Provides an HTTP client for making requests against the FastAPI app."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client


@pytest.fixture(scope="session", autouse=True)
async def cleanup():
    """Cleanup database engine after all tests."""
    yield
    await engine.dispose()
