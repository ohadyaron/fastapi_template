# app/main.py
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request

from app.core.config import settings
from app.core.exceptions import setup_exception_handlers
from app.core.health import router as health_router
from app.core.logging_config import setup_logging
from app.core.middleware import setup_middleware
from app.modules.users.router import router as user_router

# Initialize logging
setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    logger.info(f"Starting application in {settings.ENVIRONMENT} environment")

    # Startup: Create database tables (only in local/test)
    if settings.ENVIRONMENT in ["local", "test"]:
        from app.core.database import Base, engine

        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database tables created")

    # Register event handlers
    from app.core.event_bus import get_event_bus
    from app.core.event_handlers import register_all_handlers

    event_bus = get_event_bus()
    register_all_handlers(event_bus)
    logger.info("Event handlers registered")

    yield

    # Shutdown: cleanup if needed
    logger.info("Application shutting down")


# Create FastAPI application
app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    docs_url="/docs" if settings.ENVIRONMENT != "production" else None,
    redoc_url="/redoc" if settings.ENVIRONMENT != "production" else None,
    lifespan=lifespan,
    description="Production-ready FastAPI template with async SQLAlchemy, Celery, and event-driven architecture",
)

# Setup middleware
setup_middleware(app)

# Setup exception handlers
setup_exception_handlers(app)

# Include routers
app.include_router(health_router)
app.include_router(user_router, prefix="/api/v1/users", tags=["Users"])

# Only include billing in non-test environments to avoid Celery/AWS connection issues
if settings.ENVIRONMENT != "test":
    from app.modules.billing.router import router as billing_router

    app.include_router(billing_router, prefix="/api/v1/billing", tags=["Billing"])


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint."""
    return {
        "message": f"Welcome to {settings.PROJECT_NAME}",
        "version": "1.0.0",
        "environment": settings.ENVIRONMENT,
        "docs": "/docs" if settings.ENVIRONMENT != "production" else "disabled",
    }


# Prometheus metrics endpoint
@app.get("/metrics", tags=["Monitoring"])
async def metrics(request: Request):
    """Prometheus metrics endpoint."""
    from app.core.metrics import metrics_endpoint

    return await metrics_endpoint(request)
