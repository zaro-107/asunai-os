# Package Templates for Phase 1

This document provides template content for all packages that need to be created.

## Python Package Template (packages/*)

### pyproject.toml Template

```toml
[build-system]
requires = ["poetry-core"]
build-backend = "poetry.core.masonry.api"

[tool.poetry]
name = "asunai-<package-name>"
version = "1.0.0"
description = "AsunAI OS - <Package Description>"
authors = ["AsunAI Team <team@asunai.com>"]
readme = "README.md"
packages = [{ include = "asunai_<package_name>" }]

[tool.poetry.dependencies]
python = "^3.13"
# Add package-specific dependencies here
# Always depend on asunai-shared at minimum

[tool.poetry.group.dev.dependencies]
pytest = "^7.4"
pytest-asyncio = "^0.23.0"
mypy = "^1.8.0"
```

### Python Package README Template

```markdown
# AsunAI OS - <Package Name>

<One-line description of package purpose>

## Purpose

- <Primary responsibility>
- <Secondary responsibility>
- <Integration points>

## Architecture

<Explain design patterns, abstractions, and interfaces>

## Interfaces

This package defines the following abstract interfaces:

### <Interface Name>
```python
class <Interface>(ABC):
    """<Description>"""
    @abstractmethod
    async def <method>(self) -> <Type>:
        pass
```

## Adapters

Extension points ready for implementation:

- `<Adapter 1>` - <Description>
- `<Adapter 2>` - <Description>

## Usage

```python
from asunai_<package> import <Class>

# Example usage
obj = <Class>()
```

## Dependencies

- asunai-config
- asunai-shared
- <Other packages>

## Testing

```bash
pytest tests/
```

## Contributing

See CONTRIBUTING.md for guidelines.

---
**Status**: Phase 1 Foundation
```

## Node.js Package Template (packages/ui)

### package.json Template

```json
{
  "name": "@asunai/ui",
  "version": "1.0.0",
  "description": "AsunAI OS - Shared UI Types and Hooks",
  "main": "dist/index.js",
  "types": "dist/index.d.ts",
  "scripts": {
    "build": "tsc",
    "type-check": "tsc --noEmit",
    "lint": "eslint src",
    "format": "prettier --write src"
  },
  "dependencies": {},
  "devDependencies": {
    "typescript": "^5.3.0",
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "@types/react": "^18.2.0",
    "@types/react-dom": "^18.2.0"
  },
  "peerDependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0"
  },
  "exports": {
    ".": "./dist/index.js",
    "./types": "./dist/types/index.js",
    "./hooks": "./dist/hooks/index.js"
  }
}
```

### TypeScript Package README Template

```markdown
# @asunai/ui - Shared UI Types and Hooks

Centralized types and React hooks for AsunAI OS frontend applications.

## Purpose

- Define all shared TypeScript types
- Provide typed API client hooks
- Share common React hooks
- Ensure type safety across frontend

## Directory Structure

```
src/
├── types/
│   ├── index.ts          # Type exports
│   ├── api.ts            # API response types
│   └── domain.ts         # Domain types
├── hooks/
│   ├── index.ts          # Hook exports
│   ├── useApi.ts         # Typed API hook
│   └── useForm.ts        # Form handling hook
└── lib/
    └── index.ts          # Utilities
```

## Types

### Core Types

```typescript
import type { User, Organization, Resource } from '@asunai/ui/types';
```

## Hooks

### useApi

```typescript
const { data, loading, error } = useApi<User>('/api/v1/users/me');
```

### useForm

```typescript
const form = useForm({
  schema: userSchema,
  onSubmit: async (data) => { ... }
});
```

## Contributing

When adding types:
1. Keep types minimal and focused
2. Use discriminated unions for complex types
3. Document with JSDoc comments
4. Export from index.ts

---
**Status**: Phase 1 Foundation
```

## Application README Template

### apps/api README Template

```markdown
# AsunAI OS - FastAPI Backend

Main REST API backend for AsunAI OS.

## Purpose

- Central API server for all platform endpoints
- Authentication and authorization
- Multi-tenant request handling
- Service orchestration
- OpenTelemetry instrumentation

## Quick Start

```bash
# Install dependencies
poetry install

# Run development server
uvicorn main:app --reload

# Run tests
pytest

# Lint and format
ruff check .
black .
```

## Project Structure

```
├── main.py                  # FastAPI app entry
├── config.py                # Configuration
├── logging_config.py        # Logging setup
├── exceptions.py            # Exception classes
├── containers.py            # Dependency injection
├── middleware/              # HTTP middleware
├── core/                    # Core utilities
├── health/                  # Health checks
├── metrics/                 # Metrics endpoint
├── api/                     # API routes
└── tests/                   # Test suite
```

## API Endpoints

### Health Checks

- `GET /health` - Basic health check
- `GET /ready` - Readiness check

### Metrics

- `GET /metrics` - Prometheus metrics

## Environment Variables

See `.env.example` for all available configuration options.

## Development

### Creating Endpoints

1. Create request/response schemas
2. Implement route handler
3. Add error handling
4. Write tests
5. Document in OpenAPI

### Adding Middleware

Middleware lives in `middleware/` and registers in `main.py`.

## Deployment

Docker: `docker build -f Dockerfile.api -t asunai-api:latest .`

Kubernetes: See `infrastructure/kubernetes/`

---
**Status**: Phase 1 Foundation
```

### apps/web README Template

```markdown
# AsunAI OS - Next.js Frontend

Main web frontend for AsunAI OS.

## Purpose

- User-facing web application
- Real-time dashboard and UI
- Forms and data entry
- API integration layer
- Responsive design with Tailwind

## Quick Start

```bash
# Install dependencies
npm install

# Run development server
npm run dev

# Build for production
npm run build

# Run tests
npm test

# Lint and format
npm run lint
npm run format
```

## Project Structure

```
src/
├── app/                     # Next.js 15 app router
├── components/              # React components
├── lib/                     # Utilities and clients
├── hooks/                   # Custom hooks
├── store/                   # Zustand state
├── types/                   # Imported from @asunai/ui
└── styles/                  # Global styles
```

## Features

- Next.js 15 with App Router
- TypeScript strict mode
- Tailwind CSS v4
- React Hook Form
- Zustand for state
- TanStack Query for data
- Complete type safety

## Development

### Component Structure

```
components/
├── ui/                      # shadcn/ui components
├── forms/                   # Form components
├── layouts/                 # Layout components
└── features/                # Feature-specific
```

### API Integration

Never call endpoints directly:

```typescript
// ❌ WRONG
const response = await fetch('/api/v1/users');

// ✅ RIGHT
import { useApi } from '@asunai/ui/hooks';
const { data } = useApi<User[]>('/api/v1/users');
```

## Deployment

Docker: `docker build -f Dockerfile.web -t asunai-web:latest .`

Vercel: `vercel deploy`

---
**Status**: Phase 1 Foundation
```

## Service README Template

### services/rag README Template

```markdown
# AsunAI OS - RAG Service

Retrieval-Augmented Generation service for semantic search and context injection.

## Purpose

- Semantic search capability
- Vector embedding management
- Document ingestion pipeline
- RAG prompt augmentation
- Knowledge base queries

## Interfaces

### Retriever

```python
class Retriever(ABC):
    async def retrieve(self, query: str, top_k: int = 5) -> List[Document]:
        pass
```

### EmbeddingStore

```python
class EmbeddingStore(ABC):
    async def store(self, doc: Document) -> str:
        pass
    
    async def search(self, embedding: List[float]) -> List[Document]:
        pass
```

## Configuration

```python
RAG_PROVIDER=pgvector  # or openai, pinecone, etc.
EMBEDDING_MODEL=text-embedding-3-small
```

## Usage

```python
from asunai_rag import Retriever, EmbeddingStore

retriever = PgvectorRetriever()
results = await retriever.retrieve("query")
```

## Integration Points

- Vector storage: pgvector (primary), Pinecone, Weaviate
- Embeddings: OpenAI, Anthropic, local models
- Search: Full-text + semantic hybrid search

---
**Status**: Phase 1 Foundation
```

## Configuration Files

### .env.example Template Addition

```
# RAG Service
RAG_PROVIDER=pgvector
RAG_EMBEDDING_MODEL=text-embedding-3-small
RAG_EMBEDDING_DIMENSION=1536
RAG_TOP_K_RESULTS=5

# Forecasting
FORECASTING_MODEL=prophet
FORECASTING_HORIZON=30

# Simulation
SIMULATION_ENABLED=true
SIMULATION_TIMEOUT=300

# Plugin Engine
PLUGIN_DIRECTORY=./plugins
PLUGIN_AUTO_LOAD=true
PLUGIN_SANDBOX=true

# Integration
INTEGRATION_RETRY_COUNT=3
INTEGRATION_TIMEOUT_SECONDS=30
WEBHOOK_MAX_RETRIES=5
```

---

## Summary

Each package should include:

1. **pyproject.toml** or **package.json** - Dependency management
2. **README.md** - Clear purpose and usage
3. **Interfaces** - Abstract classes with ABC
4. **Adapters** - Empty directories for implementations
5. **Tests** - Test directory structure
6. **Documentation** - Integration points and examples

All packages follow:
- ✅ SOLID principles
- ✅ DRY (Don't Repeat Yourself)
- ✅ Interface-based design
- ✅ Dependency injection ready
- ✅ Async-first architecture
- ✅ Type safety (Python typing, TypeScript)

