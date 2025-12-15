# Code Quality Guide

This project uses automated code quality tools to ensure consistent, secure, and maintainable code.

## Quick Start

### Run All Checks Locally

Before committing code, run all the same checks that CI will run:

```bash
./scripts/run_checks.sh
```

### Auto-Fix Issues

To automatically fix formatting and linting issues:

```bash
./scripts/fix_code.sh
```

## Individual Tools

### Black (Code Formatting)
Automatically formats Python code to a consistent style.

```bash
# Check formatting
poetry run black --check app tests

# Auto-fix
poetry run black app tests
```

### isort (Import Sorting)
Sorts and organizes imports alphabetically and by type.

```bash
# Check import sorting
poetry run isort --check app tests

# Auto-fix
poetry run isort app tests
```

### Ruff (Linting)
Fast Python linter that checks for common errors and code smells.

```bash
# Check for issues
poetry run ruff check app tests

# Auto-fix
poetry run ruff check --fix app tests
```

### MyPy (Type Checking)
Static type checker that validates type annotations.

```bash
poetry run mypy app --ignore-missing-imports
```

**Note**: Some SQLAlchemy Column assignments may show false positives. Use `# type: ignore[assignment]` for legitimate cases.

### Bandit (Security Scanning)
Identifies common security issues in Python code.

```bash
poetry run bandit -r app -c pyproject.toml
```

### Safety (Dependency Vulnerability Check)
Checks installed dependencies for known security vulnerabilities.

```bash
poetry run safety check --json
```

### pytest (Testing)
Runs the test suite to ensure code correctness.

```bash
poetry run pytest tests/ -v
```

## Configuration

All tool configurations are defined in [pyproject.toml](../pyproject.toml):

- **Black**: Line length 100, Python 3.10+
- **isort**: Black-compatible profile, multi-line output
- **Ruff**: Enabled rules: E (pycodestyle errors), F (pyflakes), I (isort)
- **MyPy**: Strict mode with database plugin support

## CI/CD Integration

These checks automatically run on:
- Every push to any branch
- Pull requests to main/develop
- Manual workflow dispatch

See [.github/workflows/ci-cd.yml](../.github/workflows/ci-cd.yml) for the full CI pipeline.

## Pre-commit Workflow

Recommended workflow before committing:

1. Make your code changes
2. Run `./scripts/fix_code.sh` to auto-fix formatting
3. Run `./scripts/run_checks.sh` to verify all checks pass
4. Commit only if all checks pass ✅

## Troubleshooting

### Import Sorting Conflicts
If Black and isort disagree, the configuration should prevent this. Ensure you have:
```toml
[tool.isort]
profile = "black"
```

### Type Checking False Positives
For SQLAlchemy assignments that MyPy incorrectly flags:
```python
invoice.status = "paid"  # type: ignore[assignment]
```

### Dependency Check Failures
If Safety reports vulnerabilities in dependencies:
1. Review the CVE details
2. Update affected packages: `poetry update <package>`
3. If no fix available, assess risk and document

## Editor Integration

### VS Code
Install these extensions for real-time feedback:
- `ms-python.black-formatter` - Black formatting
- `ms-python.isort` - Import sorting  
- `charliermarsh.ruff` - Ruff linting
- `ms-python.mypy-type-checker` - MyPy type checking

Configure in `.vscode/settings.json`:
```json
{
  "python.formatting.provider": "black",
  "editor.formatOnSave": true,
  "[python]": {
    "editor.codeActionsOnSave": {
      "source.organizeImports": true
    }
  }
}
```

## References

- [Black Documentation](https://black.readthedocs.io/)
- [isort Documentation](https://pycqa.github.io/isort/)
- [Ruff Documentation](https://docs.astral.sh/ruff/)
- [MyPy Documentation](https://mypy.readthedocs.io/)
- [Bandit Documentation](https://bandit.readthedocs.io/)
- [Safety Documentation](https://safetycli.com/)
