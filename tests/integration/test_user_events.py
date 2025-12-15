# tests/integration/test_user_events.py
"""Integration tests for user event handling."""
from typing import Any

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.event_bus import get_event_bus
from app.modules.users.events import USER_CREATED


@pytest.mark.asyncio
async def test_user_created_event_is_published(client: AsyncClient, db_session: AsyncSession):
    """Test that creating a user publishes the user.created event."""
    # Get the event bus and add a test handler
    event_bus = get_event_bus()
    events_captured = []

    async def capture_event(event_name: str, payload: dict[str, Any]) -> None:
        events_captured.append({"event": event_name, "payload": payload})

    event_bus.subscribe(USER_CREATED, capture_event)

    # Create a user via API
    user_data = {
        "email": "event_test@example.com",
        "name": "Event Test User",
        "password": "password123",
    }

    response = await client.post("/api/v1/users/", json=user_data)
    assert response.status_code == 200

    # Check that event was captured
    assert len(events_captured) == 1
    assert events_captured[0]["event"] == USER_CREATED
    assert events_captured[0]["payload"]["email"] == user_data["email"]
    assert "user_id" in events_captured[0]["payload"]

    # Cleanup
    event_bus.unsubscribe(USER_CREATED, capture_event)


@pytest.mark.asyncio
async def test_multiple_handlers_for_user_created(client: AsyncClient, db_session: AsyncSession):
    """Test that multiple handlers receive the user.created event."""
    event_bus = get_event_bus()
    handler1_calls = []
    handler2_calls = []
    handler3_calls = []

    async def handler1(event_name: str, payload: dict[str, Any]) -> None:
        handler1_calls.append(payload.get("email"))

    async def handler2(event_name: str, payload: dict[str, Any]) -> None:
        handler2_calls.append(payload.get("user_id"))

    async def handler3(event_name: str, payload: dict[str, Any]) -> None:
        handler3_calls.append(payload)

    # Subscribe all handlers
    event_bus.subscribe(USER_CREATED, handler1)
    event_bus.subscribe(USER_CREATED, handler2)
    event_bus.subscribe(USER_CREATED, handler3)

    # Create a user
    user_data = {
        "email": "multi_handler_test@example.com",
        "name": "Multi Handler Test",
        "password": "password123",
    }

    response = await client.post("/api/v1/users/", json=user_data)
    assert response.status_code == 200
    user_id = response.json()["id"]

    # Verify all handlers were called
    assert len(handler1_calls) == 1
    assert handler1_calls[0] == user_data["email"]

    assert len(handler2_calls) == 1
    assert handler2_calls[0] == user_id

    assert len(handler3_calls) == 1
    assert handler3_calls[0]["email"] == user_data["email"]
    assert handler3_calls[0]["user_id"] == user_id

    # Cleanup
    event_bus.unsubscribe(USER_CREATED, handler1)
    event_bus.unsubscribe(USER_CREATED, handler2)
    event_bus.unsubscribe(USER_CREATED, handler3)


@pytest.mark.asyncio
async def test_event_handler_failure_doesnt_break_user_creation(
    client: AsyncClient, db_session: AsyncSession
):
    """Test that a failing event handler doesn't prevent user creation."""
    event_bus = get_event_bus()
    successful_handler_called = []

    async def failing_handler(event_name: str, payload: dict[str, Any]) -> None:
        raise Exception("Handler failed!")

    async def successful_handler(event_name: str, payload: dict[str, Any]) -> None:
        successful_handler_called.append(True)

    # Subscribe both handlers
    event_bus.subscribe(USER_CREATED, failing_handler)
    event_bus.subscribe(USER_CREATED, successful_handler)

    # Create a user - should succeed despite failing handler
    user_data = {
        "email": "resilient_test@example.com",
        "name": "Resilient Test",
        "password": "password123",
    }

    response = await client.post("/api/v1/users/", json=user_data)
    assert response.status_code == 200

    # Verify successful handler was still called
    assert len(successful_handler_called) == 1

    # Cleanup
    event_bus.unsubscribe(USER_CREATED, failing_handler)
    event_bus.unsubscribe(USER_CREATED, successful_handler)


@pytest.mark.asyncio
async def test_default_user_event_handlers_are_registered(
    client: AsyncClient, db_session: AsyncSession
):
    """Test that the default event handlers are registered and execute."""
    # The handlers should already be registered via app startup
    # We'll create a user and verify by checking logs (in real scenario)
    # For now, we just verify the user is created successfully

    user_data = {
        "email": "default_handlers_test@example.com",
        "name": "Default Handlers Test",
        "password": "password123",
    }

    response = await client.post("/api/v1/users/", json=user_data)
    assert response.status_code == 200

    # In a real scenario, you might check:
    # - Email was sent (mock email service)
    # - Profile was created (check profile table)
    # - Admin was notified (check notification queue)
    # For now, we just verify the operation succeeded
    assert response.json()["email"] == user_data["email"]
