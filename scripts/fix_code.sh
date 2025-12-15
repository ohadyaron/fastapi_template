#!/bin/bash

# Auto-fix code formatting and linting issues

echo "🔧 Auto-fixing code formatting and linting issues..."
echo "====================================================="
echo ""

# 1. Black - Auto-format code
echo "➜ Running Black to format code..."
poetry run black app tests
echo ""

# 2. isort - Auto-sort imports
echo "➜ Running isort to sort imports..."
poetry run isort app tests
echo ""

# 3. Ruff - Auto-fix linting issues
echo "➜ Running Ruff to fix linting issues..."
poetry run ruff check --fix app tests
echo ""

echo "✓ Auto-fixes complete!"
echo ""
echo "Run './scripts/run_checks.sh' to verify all checks pass"
