#!/bin/bash
# Script to start Celery worker

# Ensure we're in the project root
cd "$(dirname "$0")/.."

# Default to local environment if not set
export ENVIRONMENT=${ENVIRONMENT:-local}

# Check environment
if [ "$ENVIRONMENT" = "test" ]; then
    echo "Error: Cannot run Celery in test environment"
    exit 1
fi

# Check AWS credentials are set for production/staging
if [ "$ENVIRONMENT" != "local" ]; then
    if [ -z "$AWS_ACCESS_KEY_ID" ] || [ -z "$AWS_SECRET_ACCESS_KEY" ]; then
        echo "Error: AWS credentials not set. Please configure AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY"
        exit 1
    fi
fi

# Start Celery worker
echo "Starting Celery worker in $ENVIRONMENT environment..."
if [ "$ENVIRONMENT" = "local" ]; then
    echo "Using SQLite database broker (no AWS required)"
else
    echo "Using AWS SQS broker"
fi
echo ""

poetry run celery -A app.core.celery_app:celery_app worker \
    --loglevel=info \
    --concurrency=4 \
    --max-tasks-per-child=100
