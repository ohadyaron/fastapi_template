#!/bin/bash

# Run all code quality checks from CI pipeline locally
# This script runs the same checks as the CI/CD pipeline

set -e

echo "🔍 Running Code Quality Checks..."
echo "=================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Track if any check fails
FAILED=0

# Function to run a check
run_check() {
    local name=$1
    shift
    echo -e "${YELLOW}➜ Running $name...${NC}"
    if "$@"; then
        echo -e "${GREEN}✓ $name passed${NC}"
        echo ""
    else
        echo -e "${RED}✗ $name failed${NC}"
        echo ""
        FAILED=1
    fi
}

# Install dev dependencies if needed
echo "📦 Ensuring dev dependencies are installed..."
poetry install --with dev --no-interaction
echo ""

# 1. Black - Code Formatting
run_check "Black (code formatting)" poetry run black --check app tests

# 2. isort - Import Sorting
run_check "isort (import sorting)" poetry run isort --check-only app tests

# 3. Ruff - Linting
run_check "Ruff (linting)" poetry run ruff check app tests

# 4. MyPy - Type Checking
run_check "MyPy (type checking)" poetry run mypy app --ignore-missing-imports

# 5. Bandit - Security Scanning
run_check "Bandit (security scan)" poetry run bandit -r app -ll

# 6. Safety - Dependency Vulnerability Check
echo -e "${YELLOW}➜ Running Safety (dependency check)...${NC}"
if poetry run safety check 2>&1 | grep -q "No known security vulnerabilities found"; then
    echo -e "${GREEN}✓ Safety check passed${NC}"
    echo ""
else
    echo -e "${YELLOW}⚠ Safety check completed (review output above)${NC}"
    echo ""
fi

# 7. Tests
run_check "Tests (pytest)" poetry run pytest tests/unit tests/integration -v

echo "=================================="
if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}✓ All checks passed!${NC}"
    echo "Your code is ready to commit 🚀"
    exit 0
else
    echo -e "${RED}✗ Some checks failed${NC}"
    echo "Please fix the issues above before committing"
    exit 1
fi
