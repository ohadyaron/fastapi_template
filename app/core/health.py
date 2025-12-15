# app/core/health.py
import logging
from typing import Any

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db_session

logger = logging.getLogger(__name__)

router = APIRouter()


class HealthResponse(BaseModel):
    """Health check response model."""

    status: str
    environment: str
    version: str
    checks: dict[str, Any]


@router.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check(db: AsyncSession = Depends(get_db_session)):
    """
    Comprehensive health check endpoint.
    Returns the health status of the application and its dependencies.
    """
    checks = {}
    overall_status = "healthy"

    # Database check
    try:
        await db.execute(text("SELECT 1"))
        checks["database"] = {
            "status": "healthy",
            "type": "postgresql" if "postgresql" in settings.ASYNC_DATABASE_URL else "sqlite",
        }
    except Exception as e:
        logger.error(f"Database health check failed: {str(e)}")
        checks["database"] = {"status": "unhealthy", "error": str(e)}
        overall_status = "unhealthy"

    # Add more checks as needed (Redis, external APIs, etc.)

    return HealthResponse(
        status=overall_status,
        environment=settings.ENVIRONMENT,
        version="1.0.0",
        checks=checks,
    )


@router.get("/health/liveness", tags=["Health"])
async def liveness_check():
    """
    Liveness probe for Kubernetes.
    Returns 200 if the application is running.
    """
    return {"status": "alive"}


@router.get("/health/readiness", tags=["Health"])
async def readiness_check(db: AsyncSession = Depends(get_db_session)):
    """
    Readiness probe for Kubernetes.
    Returns 200 if the application is ready to serve traffic.
    """
    try:
        await db.execute(text("SELECT 1"))
        return {"status": "ready"}
    except Exception as e:
        logger.error(f"Readiness check failed: {str(e)}")
        return {
            "status": "not ready",
            "error": str(e),
        }, status.HTTP_503_SERVICE_UNAVAILABLE
