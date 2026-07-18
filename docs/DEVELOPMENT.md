# Development Setup Guide

This guide covers setting up your local development environment for AsunAI OS.

## Prerequisites

- **Python 3.13+** (use `.python-version` or `pyenv`)
- **Node.js 18+** and **npm/pnpm**
- **Docker** and **Docker Compose**
- **Git**

## Quick Start

```bash
# 1. Clone the repository
git clone <repository-url>
cd asun-ai-os

# 2. Run setup script
make setup

# 3. Start Docker services
make docker-up

# 4. Run database migrations
make migrate

# 5. Start development servers
make dev
```

## Detailed Setup

### 1. Environment Configuration

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Update `.env` with your local configuration:

```
# Database
DATABASE_URL=postgresql://asunai:password@localhost:5432/asunai_dev
REDIS_URL=redis://localhost:6379

# API
API_HOST=0.0.0.0
API_PORT=8000
API_DEBUG=true

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000

# AI Providers (update with your keys)
OPENAI_API_KEY=your-key-here
ANTHROPIC_API_KEY=your-key-here

# Auth
KEYCLOAK_URL=http://localhost:8080
KEYCLOAK_REALM=asunai
KEYCLOAK_CLIENT_ID=asunai-client
```

### 2. Python Setup

```bash
# Install Python 3.13 if not present
# Using pyenv:
pyenv install 3.13.0
pyenv local 3.13.0

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
make install
```

### 3. Node.js Setup

```bash
# Using nvm (recommended):
nvm use 18

# Or install directly from nodejs.org

# Install pnpm (if not already installed)
npm install -g pnpm

# Install dependencies
cd apps/web && npm install
cd packages/ui && npm install
```

### 4. Docker Services

```bash
# Start PostgreSQL, Redis, and other services
make docker-up

# Verify services are running
docker-compose ps

# View logs
docker-compose logs -f postgres
```

### 5. Database Setup

```bash
# Run migrations
make migrate

# (Optional) Seed with sample data
make seed
```

## Development Workflow

### Start Development Servers

**Option 1: Run all services**
```bash
make dev
```

**Option 2: Run individually in separate terminals**

Terminal 1 - FastAPI:
```bash
make dev-api
# Runs on http://localhost:8000
# API docs: http://localhost:8000/docs
```

Terminal 2 - Next.js:
```bash
make dev-web
# Runs on http://localhost:3000
```

Terminal 3 - Background services (if needed):
```bash
# Watch tests
cd apps/api && pytest --watch
```

### Code Quality

Before committing, run quality checks:

```bash
# Format all code
make format

# Run linters
make lint

# Run tests
make test
```

Or use pre-commit hooks (automatically runs before commits):

```bash
# Install pre-commit
pip install pre-commit

# Set up git hooks
pre-commit install

# Manually run pre-commit checks
pre-commit run --all-files
```

## Project Structure

```
asun-ai-os/
├── apps/
│   ├── api/           # FastAPI backend
│   └── web/           # Next.js frontend
├── packages/
│   ├── config/        # Configuration management
│   ├── shared/        # Shared types and utilities
│   ├── database/      # Database layer
│   ├── auth/          # Auth abstractions
│   ├── ai-core/       # AI provider abstractions
│   ├── ai-agents/     # Agent system abstractions
│   ├── workflows/     # Workflow engine abstractions
│   ├── rules/         # Rule engine abstractions
│   ├── analytics/     # Analytics and events abstractions
│   └── ui/            # Shared UI types and hooks
├── services/
│   ├── integration/   # Integration service
│   ├── plugin-engine/ # Plugin system
│   ├── rag/          # RAG service
│   ├── simulation/    # Simulation service
│   └── forecasting/   # Forecasting service
├── docs/              # Documentation
├── scripts/           # Development scripts
├── docker-compose.yml # Docker services
└── Makefile          # Development commands
```

## Common Tasks

### Running Tests

```bash
# All tests
make test

# Backend only
make test-api

# Frontend only
make test-web

# Specific test file
cd apps/api && pytest path/to/test_file.py

# With coverage
cd apps/api && pytest --cov
```

### Database Operations

```bash
# Create new migration
cd apps/api && alembic revision --autogenerate -m "description"

# Run migrations
make migrate

# Rollback last migration
cd apps/api && alembic downgrade -1

# Seed data
make seed
```

### Debugging

**Python (FastAPI)**

Using VS Code:
1. Install Python extension
2. Set breakpoints
3. Run with debugger: `F5` or `Run → Start Debugging`

Using print statements:
```python
import logging
logger = logging.getLogger(__name__)
logger.debug("Debug message", extra={"context": value})
```

**TypeScript/JavaScript (Next.js)**

Using browser DevTools:
1. Open browser console (`F12`)
2. Use debugger statement or breakpoints
3. Check Network tab for API calls

Using VS Code:
1. Install ES7+ React/Redux/React-Native snippets
2. Add debug configuration in `.vscode/launch.json`

### Useful Commands

```bash
# Clean build artifacts and cache
make clean

# Check Python imports and circular dependencies
cd apps/api && ruff check --select=F401 .

# Format code with black
cd apps/api && black .

# Type check TypeScript
cd apps/web && npm run type-check

# Build for production
cd apps/web && npm run build

# View API documentation
# Open http://localhost:8000/docs (when dev-api is running)
```

## Troubleshooting

### Port Already in Use

```bash
# Find process using port 8000
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows

# Kill process
kill -9 <PID>  # macOS/Linux
taskkill /PID <PID> /F  # Windows
```

### Docker Issues

```bash
# View container logs
docker-compose logs <service-name>

# Rebuild images
docker-compose up --build

# Remove all containers and volumes
docker-compose down -v

# Restart services
docker-compose restart
```

### Database Connection Issues

```bash
# Check PostgreSQL is running
docker-compose ps postgres

# Access PostgreSQL
docker-compose exec postgres psql -U asunai -d asunai_dev

# Drop and recreate database
docker-compose down -v
docker-compose up -d postgres
make migrate
```

### Virtual Environment Issues

```bash
# Deactivate and remove old environment
deactivate
rm -rf venv

# Create fresh environment
python -m venv venv
source venv/bin/activate

# Reinstall dependencies
make install
```

## IDE Configuration

### VS Code

Create `.vscode/settings.json`:

```json
{
  "python.linting.enabled": true,
  "python.linting.ruffEnabled": true,
  "python.formatting.provider": "black",
  "python.testing.pytestEnabled": true,
  "editor.defaultFormatter": "esbenp.prettier-vscode",
  "[python]": {
    "editor.defaultFormatter": "ms-python.python",
    "editor.formatOnSave": true
  },
  "[typescript]": {
    "editor.formatOnSave": true
  },
  "editor.codeActionsOnSave": {
    "source.fixAll.eslint": true
  }
}
```

### PyCharm

1. Set Python Interpreter: Settings → Project → Python Interpreter
2. Enable pytest: Settings → Tools → Python Integrated Tools → Default test runner
3. Install packages: View → Tool Windows → Python Packages

## Git Workflow

```bash
# Create feature branch
git checkout -b feature/your-feature-name

# Make changes and commit
git add .
git commit -m "feat: description of changes"

# Push and create pull request
git push origin feature/your-feature-name
```

## Next Steps

1. Read [CONTRIBUTING.md](../CONTRIBUTING.md) for contribution guidelines
2. Review [ARCHITECTURE.md](./ARCHITECTURE.md) for system design
3. Check individual package READMEs for implementation details
4. Start with a small feature or bug fix
5. Submit a pull request for review

## Getting Help

- Check package READMEs for specific documentation
- Review existing code for patterns and examples
- Open an issue for questions or blockers
- Ask in team communications channel
