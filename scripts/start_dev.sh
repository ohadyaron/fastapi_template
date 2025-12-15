#!/bin/bash
# Script to start development server (local mode, no Celery needed)

# Ensure we're in the project root
cd "$(dirname "$0")/.."

# Set environment to local (disables billing/Celery)
export ENVIRONMENT=local

# Start FastAPI dev server
echo "Starting FastAPI development server..."
echo "Note: Billing module is disabled in local mode"
echo "Access API docs at: http://localhost:8000/docs"
echo ""

poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
