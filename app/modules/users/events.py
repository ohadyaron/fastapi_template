# app/modules/users/events.py
"""User-related event definitions and handlers."""
import logging
from typing import Any

logger = logging.getLogger(__name__)


# Event name constants
USER_CREATED = "user.created"
USER_UPDATED = "user.updated"
USER_DELETED = "user.deleted"


# Event Handlers
async def log_user_created(event_name: str, payload: dict[str, Any]) -> None:
    """Log when a user is created."""
    user_id = payload.get("user_id")
    email = payload.get("email")
    logger.info(f"[EVENT HANDLER] User created: ID={user_id}, Email={email}")


async def send_welcome_email(event_name: str, payload: dict[str, Any]) -> None:
    """Simulate sending a welcome email when a user is created."""
    email = payload.get("email")
    logger.info(f"[EVENT HANDLER] Sending welcome email to: {email}")
    # In a real app, this would integrate with an email service
    # await email_service.send_welcome(email)


async def create_user_profile(event_name: str, payload: dict[str, Any]) -> None:
    """Create additional user profile when user is created."""
    user_id = payload.get("user_id")
    logger.info(f"[EVENT HANDLER] Creating user profile for user ID: {user_id}")
    # In a real app, this might create a profile in another service
    # await profile_service.create_profile(user_id)


async def notify_admin_new_user(event_name: str, payload: dict[str, Any]) -> None:
    """Notify admin when a new user is created."""
    user_id = payload.get("user_id")
    email = payload.get("email")
    logger.info(f"[EVENT HANDLER] Notifying admin: New user {email} (ID: {user_id})")
    # In a real app, this might send a Slack notification or similar
