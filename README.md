# 🚀 Modular Async Python Backend (FastAPI, SQLAlchemy, Celery/SQS)

This is a template for a highly scalable Python backend service built on a Modular Monolith architecture, utilizing asynchronous drivers for database access and AWS SQS for robust background task processing.

## 📦 Core Technologies

* **Web Framework:** FastAPI (Asynchronous)
* **Database:** PostgreSQL (Async Driver: `asyncpg`)
* **ORM:** SQLAlchemy 2.0+ (Async)
* **Task Queue:** Celery with AWS SQS Broker
* **Configuration:** Pydantic Settings
* **Testing:** Pytest

## 🚦 Quick Start

### 1. Install Dependencies

```bash
poetry install
```

### 2. Configure Environment

Copy the example environment file and update with your settings:

```bash
cp .env.example .env
```

**For local development without AWS:**
- Set `ENVIRONMENT=local`
- The billing module will be disabled automatically

**For production with AWS/Celery:**
- Set `ENVIRONMENT=production`
- Configure AWS credentials: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION`
- Set `TASK_COMPLETED_SNS_ARN` for SNS notifications

### 3. Run Tests

```bash
poetry run pytest -v
```

Tests run with `ENVIRONMENT=test` automatically, which:
- Uses SQLite in-memory database
- Disables Celery/AWS connections
- Skips billing module initialization

### 4. Start Development Server

**Local Development:**
```bash
./scripts/start_dev.sh
```
This sets `ENVIRONMENT=local` which:
- Uses SQLite database for fast local development
- Enables Celery with SQLite broker (no AWS required)
- Auto-creates database tables on startup

**Manual Start:**
```bash
ENVIRONMENT=local poetry run uvicorn app.main:app --reload
```

API Documentation available at: http://localhost:8000/docs

### 5. Start Celery Worker

**Local Development (SQLite Broker - No AWS):**
```bash
./scripts/start_celery.sh
```
This uses a SQLite database as the message broker for local development.

**Production (AWS SQS Broker):**
```bash
ENVIRONMENT=production ./scripts/start_celery.sh
```

**Manual Start:**
```bash
# Local
ENVIRONMENT=local poetry run celery -A app.modules.billing.tasks:app worker --loglevel=info

# Production
ENVIRONMENT=production poetry run celery -A app.modules.billing.tasks:app worker --loglevel=info
```

### 6. Test Celery

Run the demo script to test Celery task execution:
```bash
ENVIRONMENT=local poetry run python scripts/demo_celery.py
```

## 🔧 Environment Configuration

The application behavior changes based on the `ENVIRONMENT` variable:

| Environment | Database | Celery Broker | Billing Module |
|------------|----------|---------------|----------------|
| `test` | SQLite in-memory | ❌ Disabled | ✅ Enabled (mocked) |
| `local` | SQLite file | SQLite (no AWS) | ✅ Enabled |
| `staging` | PostgreSQL | AWS SQS | ✅ Enabled |
| `production` | PostgreSQL | AWS SQS | ✅ Enabled |

### Celery Broker Configuration

- **Local:** Uses SQLite database (`celery_broker.db`) as message broker - no AWS required
- **Production/Staging:** Uses AWS SQS for distributed task queuing

### Required Environment Variables

**Always Required:**
- `PROJECT_NAME`
- `ENVIRONMENT`
- `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`

**Required for Production/Staging:**
- `AWS_REGION`
- `AWS_ACCESS_KEY_ID`
- `AWS_SECRET_ACCESS_KEY`
- `TASK_COMPLETED_SNS_ARN`

## 🧪 Testing

Tests automatically use:
- SQLite in-memory database (no PostgreSQL required)
- Disabled Celery/AWS connections
- Mocked external dependencies

Run tests:
```bash
poetry run pytest -v          # Run all tests
poetry run pytest tests/unit  # Unit tests only
poetry run pytest tests/integration  # Integration tests only
```

## 📂 Project Structure

```text
my_project/
├── app/
│   ├── core/                  # Shared Configuration and Infrastructure
│   │   ├── config.py          # Pydantic Settings
│   │   ├── database.py        # Async Engine & Session Factory
│   │   └── dependencies.py    # Dependency Injection Helpers
│   │
│   ├── modules/               # Domain-specific Features (e.g., users, posts)
│   │   └── users/
│   │       ├── router.py      # API Endpoints
│   │       ├── service.py     # Business Logic
│   │       ├── repository.py  # Data Access (SQLAlchemy Queries)
│   │       ├── models.py      # SQLAlchemy Table Definition
│   │       └── schemas.py     # Pydantic DTOs
│   │
│   └── main.py                # FastAPI Entrypoint
├── tests/
│   ├── unit/                  # Tests for Services and Repositories (Mocking DB)
│   └── integration/           # Tests for API endpoints (In-memory DB)
├── .env                       # Environment Variables (Local)
└── requirements.txt           # Project Dependencies