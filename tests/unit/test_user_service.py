# tests/unit/test_user_service.py (Revisiting the previous example)
from unittest.mock import AsyncMock

import pytest

from app.modules.users.models import User  # For mock return value
from app.modules.users.schemas import UserCreate
from app.modules.users.service import UserService


@pytest.mark.asyncio
async def test_create_new_user_success():
    # Arrange: Mock the dependencies
    mock_repo = AsyncMock()
    mock_event_bus = AsyncMock()

    mock_repo.get_by_email.return_value = None
    mock_user_instance = User(id=1, email="new@example.com", name="Test")
    mock_repo.create.return_value = mock_user_instance

    user_service = UserService(user_repo=mock_repo, event_bus=mock_event_bus)
    user_data = UserCreate(email="new@example.com", name="Test", password="pw")

    # Simulate password hashing done in the router (for simplicity)
    user_data_dict = user_data.model_dump()
    user_data_dict["hashed_password"] = user_data_dict.pop("password")

    # Act
    result_user = await user_service.create_new_user(user_data_dict)

    # Assert
    mock_repo.get_by_email.assert_called_once()
    mock_repo.create.assert_called_once()
    mock_event_bus.publish.assert_called_once()
    assert result_user.email == "new@example.com"
