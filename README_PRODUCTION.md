# 🚀 Production-Ready FastAPI Template

A modern, scalable Python backend service built on a **Modular Monolith** architecture with FastAPI, async SQLAlchemy, Celery, and event-driven design.

[![CI/CD](https://github.com/yourusername/fastapi_template/workflows/CI/CD%20Pipeline/badge.svg)](https://github.com/yourusername/fastapi_template/actions)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.108+-green.svg)](https://fastapi.tiangolo.com)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

## ✨ Features

### Core Framework
- **FastAPI** - High-performance async web framework
- **SQLAlchemy 2.0+** - Async ORM with PostgreSQL support
- **Pydantic v2** - Data validation and settings management
- **Celery** - Distributed task queue with AWS SQS support

### Production Ready
- 🐳 **Docker & Docker Compose** - Multi-stage optimized builds
- 🔄 **Database Migrations** - Alembic for schema version control
- 📊 **Structured Logging** - JSON logs with correlation IDs
- 🏥 **Health Checks** - Kubernetes-compatible probes
- 🔒 **Security** - CORS, rate limiting, exception handling
- 📈 **Monitoring** - Prometheus metrics built-in
- 🚀 **CI/CD** - GitHub Actions with automated testing & deployment
- 📚 **API Documentation** - Auto-generated OpenAPI/Swagger docs

### Architecture
- 🏗️ **Modular Monolith** - Easy to maintain, easy to split
- 🎯 **Event-Driven** - Decoupled modules via event bus
- 🔌 **Repository Pattern** - Clean separation of concerns
- ⚡ **Async Everything** - Non-blocking I/O throughout

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Poetry (for dependency management)
- Docker & Docker Compose (optional)

### Local Development

```bash
# 1. Install dependencies
poetry install

# 2. Copy environment file
cp .env.example .env

# 3. Run development server
./scripts/start_dev.sh
```

Server will start at http://localhost:8000

- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **Metrics**: http://localhost:8000/metrics

### Using Docker

```bash
# Start all services (API + Database + Celery + Redis)
docker-compose up -d

# View logs
docker-compose logs -f web

# Stop services
docker-compose down
```

## 📖 Documentation

- **[Production Deployment Guide](docs/PRODUCTION_DEPLOYMENT.md)** - Comprehensive deployment instructions
- **[Celery Setup](docs/CELERY_SETUP.md)** - Background task configuration
- **[Event System](docs/EVENT_SYSTEM.md)** - Event-driven architecture guide

## 🧪 Testing

```bash
# Run all tests
poetry run pytest -v

# Run with coverage
poetry run pytest --cov=app --cov-report=html

# Run specific test suites
poetry run pytest tests/unit -v           # Unit tests
poetry run pytest tests/integration -v     # Integration tests
```

Tests use SQLite in-memory database - no external dependencies required!

## 📁 Project Structure

```
fastapi_template/
├── app/
│   ├── core/              # Core infrastructure (config, database, logging)
│   ├── modules/           # Feature modules (users, billing, etc.)
│   │   ├── users/        # User module
│   │   └── billing/      # Billing module with Celery tasks
│   └── main.py           # Application entry point
├── tests/                 # Test suite
├── alembic/              # Database migrations
├── scripts/              # Utility scripts
├── docs/                 # Documentation
├── .github/workflows/    # CI/CD pipelines
├── Dockerfile            # API container
├── Dockerfile.celery     # Celery worker container
└── docker-compose.yml    # Local development stack
```

## 🔧 Environment Configuration

The application adapts based on the `ENVIRONMENT` variable:

| Environment | Database | Celery | API Docs | Log Format |
|------------|----------|--------|----------|-----------|
| `local` | SQLite | SQLite broker | ✅ Enabled | Human-readable |
| `test` | In-memory | ❌ Disabled | ✅ Enabled | Human-readable |
| `staging` | PostgreSQL | AWS SQS | ✅ Enabled | JSON |
| `production` | PostgreSQL | AWS SQS | ❌ Disabled | JSON |

### Required Environment Variables

See [.env.example](.env.example) for all configuration options.

**Essential:**
- `ENVIRONMENT` - Runtime environment (local/test/staging/production)
- `SECRET_KEY` - Application secret key
- `DATABASE_URL` - Auto-constructed from DB_* variables

**Production:**
- `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` - AWS credentials
- `CORS_ORIGINS` - Allowed CORS origins (comma-separated)
- `ALLOWED_HOSTS` - Allowed hostnames

## 🚀 Production Deployment

### Docker (Recommended)

```bash
# Build and push images
docker build -t your-registry/fastapi-app:latest .
docker build -t your-registry/fastapi-celery:latest -f Dockerfile.celery .

# Deploy with docker-compose
docker-compose -f docker-compose.prod.yml up -d
```

### Kubernetes

```bash
# Apply configurations
kubectl apply -f k8s/

# Check deployment status
kubectl get pods
kubectl logs -f deployment/fastapi-app
```

### AWS ECS/Fargate

See [PRODUCTION_DEPLOYMENT.md](docs/PRODUCTION_DEPLOYMENT.md#aws-deployment) for detailed AWS deployment instructions.

## 📊 Monitoring

### Health Endpoints

- `/health` - Comprehensive health check with dependency status
- `/health/liveness` - Kubernetes liveness probe
- `/health/readiness` - Kubernetes readiness probe

### Metrics

Prometheus metrics at `/metrics`:
- HTTP request metrics (count, duration, in-progress)
- Celery task metrics (count, duration, status)
- Custom business metrics

### Logging

- **Local**: Human-readable console output with colors
- **Production**: Structured JSON logs with:
  - Request/correlation IDs
  - Timestamp, level, logger, message
  - Exception traces
  - Custom fields

## 🔒 Security

- ✅ **Non-root containers** - Docker images run as unprivileged users
- ✅ **CORS protection** - Configurable allowed origins
- ✅ **Rate limiting** - Built-in request throttling
- ✅ **Input validation** - Pydantic schema validation
- ✅ **Secret management** - Environment-based, never hardcoded
- ✅ **Security scanning** - Automated Bandit, Safety, Trivy scans
- ✅ **Exception handling** - Secure error messages, detailed logging

## 🛠️ Development

### Code Quality

```bash
# Format code
poetry run black app tests
poetry run isort app tests

# Lint
poetry run ruff check app tests
poetry run mypy app

# Security scan
poetry run bandit -r app
poetry run safety check
```

### Database Migrations

```bash
# Create new migration
poetry run alembic revision --autogenerate -m "Description"

# Apply migrations
poetry run alembic upgrade head

# Rollback
poetry run alembic downgrade -1
```

### Running Celery Worker

```bash
# Local (SQLite broker)
ENVIRONMENT=local poetry run celery -A app.modules.billing.tasks:app worker --loglevel=info

# Production (AWS SQS)
ENVIRONMENT=production poetry run celery -A app.modules.billing.tasks:app worker --loglevel=info
```

## 🏗️ Architecture

### Modular Monolith

Each module is self-contained with:
- **Router** - API endpoints
- **Service** - Business logic
- **Repository** - Data access layer
- **Models** - SQLAlchemy ORM models
- **Schemas** - Pydantic request/response models
- **Events** - Domain events (optional)

### Event-Driven

Modules communicate via an in-memory event bus:

```python
# Publish
event_bus.publish("user.created", {"user_id": 123})

# Subscribe
@event_bus.subscribe("user.created")
async def on_user_created(payload):
    # Handle event
    pass
```

### Async First

- Async database queries (asyncpg)
- Async HTTP requests (httpx)
- Async event handlers
- Background tasks via Celery

## 📋 API Endpoints

### Core
- `GET /` - Welcome message
- `GET /health` - Health check
- `GET /metrics` - Prometheus metrics
- `GET /docs` - Swagger UI (dev only)

### Users
- `POST /api/v1/users` - Create user
- `GET /api/v1/users/{user_id}` - Get user
- `PUT /api/v1/users/{user_id}` - Update user
- `DELETE /api/v1/users/{user_id}` - Delete user

### Billing
- `POST /api/v1/billing/invoices` - Create invoice
- `GET /api/v1/billing/invoices/{invoice_id}` - Get invoice
- `POST /api/v1/billing/invoices/{invoice_id}/process` - Process invoice (async)

## 🎯 Roadmap

- [ ] JWT Authentication & Authorization
- [ ] Redis caching layer
- [ ] WebSocket support
- [ ] GraphQL endpoint
- [ ] Multi-tenancy support
- [ ] Distributed tracing (OpenTelemetry)
- [ ] Advanced rate limiting with Redis
- [ ] API versioning strategy

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting
5. Submit a pull request

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines.

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/fastapi_template/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/fastapi_template/discussions)
- **Documentation**: See `docs/` folder

## 🙏 Acknowledgments

Built with:
- [FastAPI](https://fastapi.tiangolo.com/)
- [SQLAlchemy](https://www.sqlalchemy.org/)
- [Celery](https://docs.celeryq.dev/)
- [Pydantic](https://docs.pydantic.dev/)

---

**⭐ Star this repo if you find it useful!**

Made with ❤️ by developers, for developers.
