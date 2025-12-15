# tests/unit/test_event_bus.py
"""Unit tests for the event bus system."""
from typing import Any

import pytest

from app.core.event_bus import EventBus


@pytest.mark.asyncio
async def test_event_bus_publish_with_handler():
    """Test that events are published to subscribed handlers."""
    event_bus = EventBus()
    events_received = []

    async def test_handler(event_name: str, payload: dict[str, Any]) -> None:
        events_received.append({"event": event_name, "payload": payload})

    # Subscribe handler
    event_bus.subscribe("test.event", test_handler)

    # Publish event
    await event_bus.publish("test.event", {"data": "test"})

    # Assert handler was called
    assert len(events_received) == 1
    assert events_received[0]["event"] == "test.event"
    assert events_received[0]["payload"]["data"] == "test"


@pytest.mark.asyncio
async def test_event_bus_multiple_handlers():
    """Test that multiple handlers can subscribe to the same event."""
    event_bus = EventBus()
    handler1_called = []
    handler2_called = []

    async def handler1(event_name: str, payload: dict[str, Any]) -> None:
        handler1_called.append(payload)

    async def handler2(event_name: str, payload: dict[str, Any]) -> None:
        handler2_called.append(payload)

    # Subscribe both handlers
    event_bus.subscribe("test.event", handler1)
    event_bus.subscribe("test.event", handler2)

    # Publish event
    await event_bus.publish("test.event", {"value": 42})

    # Assert both handlers were called
    assert len(handler1_called) == 1
    assert len(handler2_called) == 1
    assert handler1_called[0]["value"] == 42
    assert handler2_called[0]["value"] == 42


@pytest.mark.asyncio
async def test_event_bus_global_handler():
    """Test that global handlers receive all events."""
    event_bus = EventBus()
    events_received = []

    async def global_handler(event_name: str, payload: dict[str, Any]) -> None:
        events_received.append(event_name)

    # Subscribe global handler
    event_bus.subscribe_all(global_handler)

    # Publish different events
    await event_bus.publish("event.one", {"data": 1})
    await event_bus.publish("event.two", {"data": 2})
    await event_bus.publish("event.three", {"data": 3})

    # Assert global handler received all events
    assert len(events_received) == 3
    assert "event.one" in events_received
    assert "event.two" in events_received
    assert "event.three" in events_received


@pytest.mark.asyncio
async def test_event_bus_unsubscribe():
    """Test unsubscribing a handler from an event."""
    event_bus = EventBus()
    call_count = []

    async def test_handler(event_name: str, payload: dict[str, Any]) -> None:
        call_count.append(1)

    # Subscribe and publish
    event_bus.subscribe("test.event", test_handler)
    await event_bus.publish("test.event", {})
    assert len(call_count) == 1

    # Unsubscribe and publish again
    event_bus.unsubscribe("test.event", test_handler)
    await event_bus.publish("test.event", {})
    assert len(call_count) == 1  # Should still be 1, not called again


@pytest.mark.asyncio
async def test_event_bus_handler_exception():
    """Test that exceptions in handlers don't break event publishing."""
    event_bus = EventBus()
    handler2_called = []

    async def failing_handler(event_name: str, payload: dict[str, Any]) -> None:
        raise ValueError("Handler failed!")

    async def working_handler(event_name: str, payload: dict[str, Any]) -> None:
        handler2_called.append(payload)

    # Subscribe both handlers
    event_bus.subscribe("test.event", failing_handler)
    event_bus.subscribe("test.event", working_handler)

    # Publish event - should not raise exception
    await event_bus.publish("test.event", {"value": 100})

    # Working handler should still be called
    assert len(handler2_called) == 1
    assert handler2_called[0]["value"] == 100


@pytest.mark.asyncio
async def test_event_bus_clear_handlers():
    """Test clearing all handlers."""
    event_bus = EventBus()
    call_count = []

    async def test_handler(event_name: str, payload: dict[str, Any]) -> None:
        call_count.append(1)

    # Subscribe and verify it works
    event_bus.subscribe("test.event", test_handler)
    await event_bus.publish("test.event", {})
    assert len(call_count) == 1

    # Clear handlers
    event_bus.clear_handlers()

    # Publish again - handler should not be called
    await event_bus.publish("test.event", {})
    assert len(call_count) == 1  # Still 1, not incremented


@pytest.mark.asyncio
async def test_event_bus_no_handlers():
    """Test publishing event with no subscribed handlers."""
    event_bus = EventBus()

    # Should not raise exception
    await event_bus.publish("unhandled.event", {"data": "test"})
