# app/core/celery_app.py
from app.core.config import settings


def get_celery_app():
    """Lazy initialization of Celery app to avoid connection during tests."""
    # Skip Celery initialization in test environment
    if settings.ENVIRONMENT == "test":
        return None

    from celery import Celery
    from kombu import Exchange, Queue

    # Configure broker based on environment
    if settings.ENVIRONMENT == "local":
        # Use SQLite database as broker for local development (no AWS needed)
        BROKER_URL = "sqla+sqlite:///celery_broker.db"
        DB_URL = "db+sqlite:///celery_results.db"
    else:
        # Production/Staging: Use AWS SQS as broker
        BROKER_URL = f"sqs://{settings.AWS_ACCESS_KEY_ID}:{settings.AWS_SECRET_ACCESS_KEY}@"
        # Build PostgreSQL URL for result backend
        DB_URL = f"db+postgresql://{settings.DB_USER}:{settings.DB_PASSWORD}@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"

    # Define a default queue for tasks
    DEFAULT_QUEUE = Queue(
        "celery_default", Exchange("celery_default"), routing_key="celery_default"
    )

    # Initialize Celery
    celery_app = Celery("my_project_tasks", broker=BROKER_URL, backend=DB_URL)

    # Configure broker transport options based on environment
    if settings.ENVIRONMENT == "local":
        # SQLite broker doesn't need special transport options
        broker_transport_options = {}
    else:
        # SQS broker needs region and queue prefix
        broker_transport_options = {
            "region": settings.AWS_REGION,
            "queue_name_prefix": settings.PROJECT_NAME.lower().replace(" ", "-") + "-",
        }

    # Configure Celery settings
    celery_app.conf.update(
        # Broker Configuration
        broker_transport_options=broker_transport_options,
        # Task Configuration
        task_serializer="json",
        accept_content=["json"],
        result_serializer="json",
        timezone="UTC",
        enable_utc=True,
        # Define custom queues (if needed)
        task_queues=(DEFAULT_QUEUE,),
        task_default_queue="celery_default",
        task_default_exchange="celery_default",
        task_default_routing_key="celery_default",
    )

    return celery_app


# Lazy instance - will be initialized on first import in non-test environments
_celery_app_instance = None


def celery_app():
    """Get or create the Celery app instance."""
    global _celery_app_instance
    if _celery_app_instance is None:
        _celery_app_instance = get_celery_app()
    return _celery_app_instance
