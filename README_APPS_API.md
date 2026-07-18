# AsunAI OS - FastAPI Backend (apps/api/)

FastAPI-based backend application for AsunAI OS. Serves all REST API endpoints for the platform.

## Purpose

- Main API server for the AsunAI OS platform
- Handles all REST API requests
- Manages authentication, authorization, and multi-tenancy
- Orchestrates business logic across domain services
- Integrates with AI providers and external services

## Directory Structure

```
apps/api/
├── pyproject.toml             # Poetry configuration
├── README.md                  # Package documentation
├── main.py                    # FastAPI application entry point
├── config.py                  # Configuration loading
├── logging_config.py          # Logging setup
├── exceptions.py              # Custom exceptions
├── containers.py              # Dependency injection
├── middleware/
│   ├── __init__.py
│   ├── exception_handler.py   # Exception handling middleware
│   ├── logging.py             # Request/response logging middleware
│   └── cors.py                # CORS configuration middleware
├── core/
│   ├── __init__.py
│   ├── constants.py           # Application constants
│   └── enums.py               # Shared enumerations
├── health/
│   ├── __init__.py
│   └── routes.py              # Health check endpoints (/health, /ready)
├── metrics/
│   ├── __init__.py
│   └── routes.py              # Prometheus metrics endpoint
├── api/
│   ├── __init__.py
│   ├── versioning.py          # API version management
│   └── routes.py              # Main router (empty, ready for endpoints)
└── tests/
    └── __init__.py            # Test directory
```

## Configuration

Configuration loaded from `.env` file and environment variables via asunai-config package.

## Running

```bash
# Development
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Production
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

## Documentation

- API Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI: http://localhost:8000/openapi.json

## Health Endpoints

- `GET /health` - Basic health check
- `GET /ready` - Readiness check (includes dependencies)
- `GET /metrics` - Prometheus metrics

## Architecture

- REST API-first design
- Layered architecture with services and repositories
- Dependency injection throughout
- Async-first implementation
- Multi-tenant support
- OpenTelemetry instrumentation ready

## Dependencies

See pyproject.toml for complete list.

---
**Status**: Phase 1 Foundation
