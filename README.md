# FastAPI Microservices Starter

A production-ready FastAPI template you can fork and ship. Not a toy.

[![CI](https://github.com/anilch963/fastapi-microservices-starter/actions/workflows/ci.yml/badge.svg)](https://github.com/anilch963/fastapi-microservices-starter/actions/workflows/ci.yml)
[![codecov](https://codecov.io/gh/anilch963/fastapi-microservices-starter/graph/badge.svg)](https://codecov.io/gh/anilch963/fastapi-microservices-starter)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## What's included

| Concern | Solution |
|---|---|
| API framework | FastAPI 0.115+ with automatic OpenAPI docs |
| Database | Async SQLAlchemy 2.0 + PostgreSQL via asyncpg |
| Migrations | Alembic with async engine support |
| Validation | Pydantic v2 schemas with field validators |
| Authentication | JWT access + refresh tokens (HS256), OAuth2 password flow |
| Authorization | Role-based (superuser guard via FastAPI dependency) |
| Rate limiting | slowapi — configurable per-route or globally |
| Structured logging | structlog with JSON output + request-ID propagation |
| Background tasks | Celery + Redis — email tasks wired up and ready |
| Health checks | `/api/v1/health` and `/api/v1/health/db` endpoints |
| Tests | pytest-asyncio suite, 80%+ coverage enforced |
| Containerization | Multi-stage Dockerfile + docker-compose for local dev |
| CI/CD | GitHub Actions: lint → test → Docker build |

## Quick start

### With Docker (recommended)

```bash
cp .env.example .env
docker compose up --build
```

API is at `http://localhost:8000` · Docs at `http://localhost:8000/docs`

### Local dev

```bash
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cp .env.example .env
# edit .env with your DB/Redis URLs

alembic upgrade head
uvicorn app.main:app --reload
```

## Project layout

```
app/
├── main.py          # App factory — middleware, routers, exception handlers
├── config.py        # Pydantic Settings — env-driven, cached with lru_cache
├── database.py      # Async engine + session + Base
├── dependencies.py  # Reusable FastAPI deps: CurrentUser, SuperUser, DBDep
├── models/          # SQLAlchemy ORM models
├── schemas/         # Pydantic v2 request/response schemas
├── routers/         # Thin HTTP layer — delegates to services
├── services/        # Business logic — auth, users
├── middleware/      # Structured logging middleware
└── tasks/           # Celery app + task definitions
alembic/             # Migration env and versions
tests/               # pytest-asyncio suite with fixtures + coverage
```

## API endpoints

```
POST   /api/v1/auth/login       OAuth2 password login → access + refresh tokens
POST   /api/v1/auth/refresh     Exchange refresh token → new token pair

POST   /api/v1/users            Register new user
GET    /api/v1/users/me         Current user profile
PATCH  /api/v1/users/me         Update own profile
GET    /api/v1/users            List users (superuser only, paginated)
GET    /api/v1/users/{id}       Get user by ID (superuser only)

GET    /api/v1/health           Liveness check
GET    /api/v1/health/db        DB connectivity check
```

## Running tests

```bash
# Local (requires Postgres + Redis running)
pytest

# In Docker (no local dependencies needed)
docker compose -f docker-compose.test.yml up --abort-on-container-exit
```

## Database migrations

```bash
# Generate a migration after changing models
alembic revision --autogenerate -m "describe your change"

# Apply
alembic upgrade head

# Rollback one step
alembic downgrade -1
```

## Environment variables

See [`.env.example`](.env.example) for the full list. Key ones:

| Variable | Default | Notes |
|---|---|---|
| `SECRET_KEY` | `change-me` | **Must be overridden in production** |
| `DATABASE_URL` | local Postgres | asyncpg DSN |
| `REDIS_URL` | local Redis | used by Celery broker |
| `RATE_LIMIT_DEFAULT` | `100/minute` | slowapi format |
| `APP_ENV` | `development` | set to `production` to disable docs UI |

## Adding a new resource

1. Add a model in `app/models/`
2. Add Pydantic schemas in `app/schemas/`
3. Add service functions in `app/services/`
4. Add a router in `app/routers/` and mount it in `app/main.py`
5. Generate a migration: `alembic revision --autogenerate -m "add <resource>"`
6. Add tests in `tests/`



