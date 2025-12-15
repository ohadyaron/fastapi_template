# app/core/event_bus.py
import logging
from collections import defaultdict
from collections.abc import Awaitable, Callable
from typing import Any

logger = logging.getLogger(__name__)

# Type alias for event handlers
EventHandler = Callable[[str, dict[str, Any]], Awaitable[None]]


class EventBus:
    """Async event bus for publishing and subscribing to domain events."""

    def __init__(self):
        self._handlers: dict[str, list[EventHandler]] = defaultdict(list)
        self._global_handlers: list[EventHandler] = []

    def subscribe(self, event_name: str, handler: EventHandler) -> None:
        """Subscribe a handler to a specific event."""
        self._handlers[event_name].append(handler)
        logger.debug(f"Handler subscribed to event: {event_name}")

    def subscribe_all(self, handler: EventHandler) -> None:
        """Subscribe a handler to all events."""
        self._global_handlers.append(handler)
        logger.debug("Handler subscribed to all events")

    def unsubscribe(self, event_name: str, handler: EventHandler) -> None:
        """Unsubscribe a handler from a specific event."""
        if handler in self._handlers[event_name]:
            self._handlers[event_name].remove(handler)
            logger.debug(f"Handler unsubscribed from event: {event_name}")

    async def publish(self, event_name: str, payload: dict[str, Any]) -> None:
        """Publish an event to all subscribed handlers."""
        logger.info(f"Publishing event: {event_name}", extra={"payload": payload})

        # Get specific handlers for this event
        handlers = self._handlers.get(event_name, [])

        # Add global handlers
        all_handlers = handlers + self._global_handlers

        # Execute all handlers
        for handler in all_handlers:
            try:
                await handler(event_name, payload)
            except Exception as e:
                logger.error(
                    f"Error executing handler for event {event_name}: {e}",
                    exc_info=True,
                )

    def clear_handlers(self) -> None:
        """Clear all event handlers (useful for testing)."""
        self._handlers.clear()
        self._global_handlers.clear()
        logger.debug("All event handlers cleared")


# Global event bus instance (singleton pattern)
_event_bus_instance: EventBus | None = None


def get_event_bus() -> EventBus:
    """Get or create the global event bus instance."""
    global _event_bus_instance
    if _event_bus_instance is None:
        _event_bus_instance = EventBus()
    return _event_bus_instance


def reset_event_bus() -> None:
    """Reset the global event bus instance (useful for testing)."""
    global _event_bus_instance
    _event_bus_instance = None
