# Celery Configuration Guide

## Overview

This project uses Celery for asynchronous task processing with environment-specific broker configurations:

- **Local Development:** SQLite database broker (no AWS required)
- **Production/Staging:** AWS SQS broker for distributed processing

## Local Development Setup

### 1. Start the Application

```bash
ENVIRONMENT=local poetry run uvicorn app.main:app --reload
```

### 2. Start Celery Worker

```bash
ENVIRONMENT=local poetry run celery -A app.modules.billing.tasks:app worker --loglevel=info --concurrency=2
```

Or use the helper script:
```bash
./scripts/start_celery.sh
```

### 3. Test Celery

Run the demo script to verify Celery is working:
```bash
ENVIRONMENT=local poetry run python scripts/demo_celery.py
```

You should see:
```
✅ Task submitted successfully!
   Task ID: ae20b7b7-fc5c-46f5-926a-c660cd6d9858
   
✅ Task completed successfully!
   Result: {'status': 'success', 'invoice_id': 12345}
```

## Architecture

### Broker Configuration

The broker is configured in [app/core/celery_app.py](../app/core/celery_app.py):

```python
if settings.ENVIRONMENT == "local":
    # Use SQLite database as broker for local development
    BROKER_URL = "sqla+sqlite:///celery_broker.db"
    DB_URL = "db+sqlite:///celery_results.db"
else:
    # Production: Use AWS SQS as broker
    BROKER_URL = f"sqs://{settings.AWS_ACCESS_KEY_ID}:{settings.AWS_SECRET_ACCESS_KEY}@"
    DB_URL = f"db+postgresql://..."
```

### Transport Options

Transport options are environment-specific:

```python
if settings.ENVIRONMENT == "local":
    broker_transport_options = {}  # SQLite needs no special options
else:
    broker_transport_options = {
        'region': settings.AWS_REGION,
        'queue_name_prefix': settings.PROJECT_NAME.lower().replace(' ', '-') + '-',
    }
```

### Task Implementation

Tasks are defined in module-specific files (e.g., [app/modules/billing/tasks.py](../app/modules/billing/tasks.py)):

```python
from app.core.celery_app import celery_app

app = celery_app()

if app is not None:
    @app.task(name="billing:process_invoice", acks_late=True)
    def process_invoice_task(invoice_id: int):
        # Task implementation
        pass
```

**Important:** Tasks are conditionally defined only when Celery is available (not in test environment).

## Environment Behavior

| Environment | Celery Available | Broker Type | AWS Required |
|------------|------------------|-------------|--------------|
| test | ❌ No | N/A | ❌ No |
| local | ✅ Yes | SQLite | ❌ No |
| staging | ✅ Yes | AWS SQS | ✅ Yes |
| production | ✅ Yes | AWS SQS | ✅ Yes |

## Testing

### Unit Tests

Tests automatically disable Celery by setting `ENVIRONMENT=test`:

```python
# pytest.ini
[pytest]
env =
    ENVIRONMENT=test
```

This ensures:
- `celery_app()` returns `None`
- No AWS connections are attempted
- Tests run quickly without external dependencies

### Manual Testing

1. Start the worker:
   ```bash
   ENVIRONMENT=local ./scripts/start_celery.sh
   ```

2. Submit a task:
   ```bash
   ENVIRONMENT=local poetry run python scripts/demo_celery.py
   ```

3. Check worker logs to see task execution

## Production Deployment

### AWS Configuration

Required environment variables:
```bash
ENVIRONMENT=production
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
TASK_COMPLETED_SNS_ARN=arn:aws:sns:...
```

### Start Worker

```bash
ENVIRONMENT=production poetry run celery -A app.modules.billing.tasks:app worker \
  --loglevel=info \
  --concurrency=4 \
  --autoscale=10,3
```

### Monitoring

- **Celery Flower:** Web-based monitoring tool
  ```bash
  poetry add flower
  celery -A app.modules.billing.tasks:app flower
  ```

- **AWS CloudWatch:** Monitor SQS queue depth and task execution metrics

## Common Issues

### Issue: Worker can't connect to broker

**Symptoms:**
```
TypeError: Invalid argument(s) 'region','queue_name_prefix' sent to create_engine()
```

**Solution:** 
Ensure `ENVIRONMENT` is set correctly. SQLite broker doesn't accept SQS-specific options.

### Issue: Tasks not executing

**Checklist:**
1. ✅ Worker is running
2. ✅ `ENVIRONMENT` matches between app and worker
3. ✅ Task is properly registered (visible in worker startup logs)
4. ✅ Broker URL is correct for the environment

### Issue: Import errors in tasks

**Problem:** Tasks can't access FastAPI dependencies

**Solution:** 
Tasks must be self-contained. Create fresh database sessions within the task:

```python
@app.task(name="billing:process_invoice")
def process_invoice_task(invoice_id: int):
    # Create fresh DB session
    from app.core.database import async_session_maker
    
    async with async_session_maker() as session:
        # Use session for DB operations
        pass
```

## Files Generated

When running locally, Celery creates these files:

- `celery_broker.db` - SQLite database used as message broker
- `celery_results.db` - Task results backend
- `celery_worker.log` - Worker output (if redirected)

These are gitignored and safe to delete.

## Additional Resources

- [Celery Documentation](https://docs.celeryproject.org/)
- [Celery with AWS SQS](https://docs.celeryproject.org/en/stable/getting-started/backends-and-brokers/sqs.html)
- [Event System Documentation](./EVENT_SYSTEM.md) - Alternative to Celery for in-process async operations
