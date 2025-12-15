# app/modules/users/router.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db_session
from app.core.event_bus import EventBus, get_event_bus
from app.modules.users.repository import UserRepository
from app.modules.users.schemas import UserCreate, UserResponse
from app.modules.users.service import UserService

router = APIRouter()


# Dependency Helper to instantiate the Service
def get_user_service(
    db: AsyncSession = Depends(get_db_session),
    event_bus: EventBus = Depends(get_event_bus),
) -> UserService:
    repo = UserRepository(db=db)
    return UserService(user_repo=repo, event_bus=event_bus)


@router.post("/", response_model=UserResponse)
async def create_user_endpoint(
    user_in: UserCreate, service: UserService = Depends(get_user_service)
):
    try:
        # In a real app, hash the password before passing to service
        user_data = user_in.model_dump()
        user_data["hashed_password"] = user_data.pop("password")

        user = await service.create_new_user(user_data)
        return user
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{user_id}", response_model=UserResponse)
async def get_user_endpoint(user_id: int, service: UserService = Depends(get_user_service)):
    user = await service.get_user_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user
