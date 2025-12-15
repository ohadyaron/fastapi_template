# app/core/middleware.py
import logging
import time
import uuid
from collections.abc import Callable

from fastapi import Request, Response, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.cors import CORSMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.core.config import settings

logger = logging.getLogger(__name__)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Log all incoming requests and responses."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Generate request ID
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id

        # Log request
        start_time = time.time()
        logger.info(
            f"Request started: {request.method} {request.url.path}",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "client_ip": request.client.host if request.client else None,
            },
        )

        # Process request
        try:
            response = await call_next(request)
        except Exception as e:
            logger.error(
                f"Request failed: {str(e)}",
                extra={"request_id": request_id},
                exc_info=True,
            )
            raise

        # Log response
        process_time = time.time() - start_time
        logger.info(
            f"Request completed: {request.method} {request.url.path} - Status: {response.status_code}",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "process_time": f"{process_time:.3f}s",
            },
        )

        # Add request ID to response headers
        response.headers["X-Request-ID"] = request_id
        return response


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Simple in-memory rate limiting (for production, use Redis)."""

    def __init__(self, app, calls: int = 100, period: int = 60):
        super().__init__(app)
        self.calls = calls
        self.period = period
        self.clients: dict[str, list[float]] = {}

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Skip rate limiting in test environment
        if settings.ENVIRONMENT == "test":
            return await call_next(request)

        client_ip = request.client.host if request.client else "unknown"
        current_time = time.time()

        # Clean up old entries
        self.clients = {
            ip: times
            for ip, times in self.clients.items()
            if any(t > current_time - self.period for t in times)
        }

        # Check rate limit
        if client_ip in self.clients:
            # Filter timestamps within the period
            self.clients[client_ip] = [
                t for t in self.clients[client_ip] if t > current_time - self.period
            ]

            if len(self.clients[client_ip]) >= self.calls:
                logger.warning(
                    f"Rate limit exceeded for {client_ip}",
                    extra={"client_ip": client_ip},
                )
                return JSONResponse(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    content={"detail": "Too many requests"},
                )
        else:
            self.clients[client_ip] = []

        # Add current request
        self.clients[client_ip].append(current_time)

        return await call_next(request)


def setup_middleware(app):
    """Configure all middleware for the application."""

    # CORS middleware
    cors_origins = (
        settings.CORS_ORIGINS.split(",")
        if hasattr(settings, "CORS_ORIGINS") and settings.CORS_ORIGINS
        else ["*"]
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Trusted host middleware (production only)
    if settings.ENVIRONMENT == "production":
        allowed_hosts = (
            settings.ALLOWED_HOSTS.split(",")
            if hasattr(settings, "ALLOWED_HOSTS") and settings.ALLOWED_HOSTS
            else ["*"]
        )
        app.add_middleware(TrustedHostMiddleware, allowed_hosts=allowed_hosts)

    # Prometheus metrics middleware (production and staging)
    if settings.ENVIRONMENT in ["production", "staging"]:
        try:
            from app.core.metrics import PrometheusMiddleware

            app.add_middleware(PrometheusMiddleware)
        except ImportError:
            logger.warning("Prometheus client not installed, metrics disabled")

    # Request logging middleware
    app.add_middleware(RequestLoggingMiddleware)

    # Rate limiting middleware (customize as needed)
    if settings.ENVIRONMENT != "test":
        app.add_middleware(RateLimitMiddleware, calls=100, period=60)
