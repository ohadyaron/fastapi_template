#!/bin/bash

# Health check script for production

set -e

HEALTH_URL="${HEALTH_URL:-http://localhost:8000/health}"
MAX_RETRIES="${MAX_RETRIES:-3}"
RETRY_DELAY="${RETRY_DELAY:-5}"

for i in $(seq 1 $MAX_RETRIES); do
  echo "Health check attempt $i of $MAX_RETRIES..."
  
  response=$(curl -s -o /dev/null -w "%{http_code}" $HEALTH_URL || echo "000")
  
  if [ "$response" = "200" ]; then
    echo "✓ Health check passed"
    exit 0
  fi
  
  echo "✗ Health check failed (HTTP $response)"
  
  if [ $i -lt $MAX_RETRIES ]; then
    echo "Retrying in ${RETRY_DELAY}s..."
    sleep $RETRY_DELAY
  fi
done

echo "✗ Health check failed after $MAX_RETRIES attempts"
exit 1
