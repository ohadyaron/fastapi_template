#!/bin/bash

# Production startup script for FastAPI application

set -e

echo "Starting FastAPI application..."

# Wait for database to be ready
echo "Waiting for database..."
while ! nc -z ${DB_HOST:-localhost} ${DB_PORT:-5432}; do
  sleep 1
done
echo "Database is ready!"

# Run database migrations
if [ "${RUN_MIGRATIONS:-true}" = "true" ]; then
  echo "Running database migrations..."
  poetry run alembic upgrade head
  echo "Migrations completed!"
fi

# Start the application
echo "Starting uvicorn server..."
exec poetry run uvicorn app.main:app \
  --host 0.0.0.0 \
  --port ${PORT:-8000} \
  --workers ${WORKERS:-4} \
  --log-config logging.conf \
  --no-access-log
