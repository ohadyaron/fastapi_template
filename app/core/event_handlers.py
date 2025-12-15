# app/core/event_handlers.py
"""Central event handler registration."""
import logging

from app.core.event_bus import EventBus
from app.modules.users import events as user_events

logger = logging.getLogger(__name__)


def register_all_handlers(event_bus: EventBus) -> None:
    """Register all event handlers with the event bus."""
    logger.info("Registering event handlers...")

    # User event handlers
    event_bus.subscribe(user_events.USER_CREATED, user_events.log_user_created)
    event_bus.subscribe(user_events.USER_CREATED, user_events.send_welcome_email)
    event_bus.subscribe(user_events.USER_CREATED, user_events.create_user_profile)
    event_bus.subscribe(user_events.USER_CREATED, user_events.notify_admin_new_user)

    # Add more handlers for other events here

    logger.info("Event handlers registered successfully")
