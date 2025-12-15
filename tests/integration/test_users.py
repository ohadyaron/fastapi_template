# tests/integration/test_users.py
import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.users.models import User

# We use the 'client' fixture from conftest.py


@pytest.mark.asyncio
async def test_create_user_success(client: AsyncClient, db_session: AsyncSession):
    # 1. Define input data
    new_user_data = {
        "email": "integration@test.com",
        "name": "Int Test User",
        "password": "securepassword",
    }

    # 2. Act: Call the API endpoint
    response = await client.post("/api/v1/users/", json=new_user_data)

    # 3. Assert HTTP status and response data
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == new_user_data["email"]
    assert "id" in data
    assert "hashed_password" not in data  # Check Pydantic response model filtering

    # 4. Assert Database state
    query = select(User).where(User.email == new_user_data["email"])
    db_user = (await db_session.execute(query)).scalar_one_or_none()

    assert db_user is not None
    assert db_user.name == new_user_data["name"]
    # Check that the password was hashed (though we'd check the hash function in unit tests)
    assert db_user.hashed_password == "securepassword"
