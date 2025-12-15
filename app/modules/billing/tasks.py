# app/modules/billing/tasks.py
import logging

from app.core.celery_app import celery_app

logger = logging.getLogger(__name__)

# Get celery app instance
app = celery_app()

if app is not None:

    @app.task(name="billing:process_invoice", acks_late=True)
    def process_invoice_task(invoice_id: int):
        """
        Task to asynchronously process a billing invoice.
        """
        logger.info(f"Processing invoice {invoice_id} via Celery task")
        # ⚠️ IMPORTANT: Tasks must be self-contained!
        # They cannot rely on FastAPI's Dependency Injection.

        # For this demo, we'll do a simple simulation.
        # In a real app, you'd need to:
        # 1. Create a fresh database session within the task
        # 2. Instantiate repositories and services with that session
        # 3. Process the invoice
        # 4. Close the session

        try:
            # Simulate invoice processing
            import time

            time.sleep(1)  # Simulate work
            logger.info(f"Successfully processed invoice {invoice_id}")
            return {"status": "success", "invoice_id": invoice_id}
        except Exception as e:
            logger.error(f"Failed to process invoice {invoice_id}: {e}")
            # Celery will retry if an unhandled exception is raised
            raise process_invoice_task.retry(exc=e, countdown=60)

else:
    # Mock task for test environment
    def process_invoice_task(invoice_id: int):
        logger.info(f"Skipping invoice {invoice_id} processing (test environment)")
        return {"status": "skipped", "invoice_id": invoice_id}
