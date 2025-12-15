# app/modules/users/service.py
from typing import Any

from app.modules.users.events import USER_CREATED
from app.modules.users.models import User
from app.modules.users.repository import UserRepository


class UserService:
    def __init__(
        self, user_repo: UserRepository, event_bus: Any
    ):  # Use Any for EventBus for simplicity
        self.user_repo = user_repo
        self.event_bus = event_bus

    async def create_new_user(self, user_data: dict) -> User:
        # 1. Business Logic: Check for existence
        existing_user = await self.user_repo.get_by_email(user_data["email"])
        if existing_user:
            raise ValueError("User already exists")

        # 2. Data Persistence
        new_user = await self.user_repo.create(user_data)

        # 3. Publish event
        if self.event_bus and hasattr(self.event_bus, "publish"):
            await self.event_bus.publish(
                event_name=USER_CREATED,
                payload={"user_id": new_user.id, "email": new_user.email},
            )

        return new_user

    async def get_user_by_id(self, user_id: int) -> User | None:
        """Retrieve a user by ID."""
        return await self.user_repo.get_by_id(user_id)
