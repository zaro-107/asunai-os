# AsunAI Database Module

Production-grade asynchronous database layer for AsunAI OS.

## Overview

This module provides:

- **Async SQLAlchemy 2.x** engine with full async/await support
- **Connection pooling** with configurable pool sizes
- **Retry logic** with exponential backoff for resilient connections
- **Health checks** for database monitoring
- **FastAPI dependency injection** for clean API integration
- **PostgreSQL + AsyncPG** support
- **Multi-environment configuration** (dev, staging, production)

## Installation

```bash
pip install asunai-database
```

## Quick Start

### 1. Initialize Connection Manager

In your FastAPI app startup:

```python
from fastapi import FastAPI
from asunai_config import get_settings
from asunai_database import DatabaseConnectionManager, set_connection_manager

app = FastAPI()
settings = get_settings()

@app.on_event("startup")
async def startup():
    # Create and initialize connection manager
    db_manager = DatabaseConnectionManager(settings)
    await db_manager.initialize()
    
    # Set globally for dependency injection
    set_connection_manager(db_manager)

@app.on_event("shutdown")
async def shutdown():
    # Gracefully close connections
    db_manager = get_connection_manager()
    await db_manager.shutdown()
```

### 2. Use in FastAPI Routes

```python
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from asunai_database import get_db_session

@app.get("/items/")
async def get_items(session: AsyncSession = Depends(get_db_session)):
    # Use session for queries
    result = await session.execute(select(Item))
    return result.scalars().all()
```

### 3. Configuration

Set environment variables:

```bash
# Database
DB_DRIVER=postgresql           # Driver: postgresql, mysql, sqlite
DB_USER=postgres               # Database user
DB_PASSWORD=password           # Database password
DB_HOST=localhost              # Database host
DB_PORT=5432                   # Database port
DB_NAME=asunai                 # Database name

# Connection Pool
DB_POOL_SIZE=20                # Minimum connections
DB_MAX_OVERFLOW=40             # Additional connections
DB_ECHO=false                  # Log SQL queries
DB_SSL_MODE=prefer             # SSL mode: require, prefer, disable

# Retry
RETRY_ATTEMPTS=3               # Connection retry attempts
RETRY_DELAY=0.1                # Initial retry delay (seconds)
RETRY_BACKOFF=2.0              # Retry backoff multiplier
```

## Architecture

### DatabaseConnectionManager

Main class for managing async database connections:

```python
from asunai_database import DatabaseConnectionManager
from asunai_config import get_settings

settings = get_settings()
manager = DatabaseConnectionManager(settings)

# Initialize (call on app startup)
await manager.initialize()

# Get session for queries
async with manager.session() as session:
    result = await session.execute(query)
    items = result.scalars().all()

# Health check
health = await manager.health_check()
print(health)  # {"status": "healthy", "response_time_ms": 2.3, ...}

# Shutdown (call on app shutdown)
await manager.shutdown()
```

### Dependencies

FastAPI dependency functions for injection:

```python
from asunai_database import get_db_session
from fastapi import Depends

# In your route
async def my_endpoint(session: AsyncSession = Depends(get_db_session)):
    # Session automatically managed
    pass
```

### Health Checks

Monitor database status:

```python
from asunai_database import create_health_check, get_connection_manager

health_check = create_health_check(get_connection_manager())

# Check if healthy
is_healthy = await health_check.check_connection()

# Get detailed status
status = await health_check.check()
print(status)

# Get pool info
pool_info = await health_check.get_pool_status()
```

### Pagination

Utilities for pagination and sorting:

```python
from asunai_database import PaginationParams, PageMetadata

# Request parameters
params = PaginationParams(page=1, limit=20)

# Calculate offset
offset = params.offset  # 0

# Create paginated response
metadata = PageMetadata.calculate(
    page=1,
    limit=20,
    total=100
)

response = {
    "items": items,
    "metadata": metadata.model_dump()
}
```

## Features

### Connection Pooling

Configurable pool with queue-based connection management:

- Maintains minimum pool size
- Scales up to max_overflow on demand
- Automatic connection recycling
- Health checks before reusing connections

### Retry Logic

Automatic connection retry with exponential backoff:

```python
# Configuration
retry_attempts: int = 3       # Number of retry attempts
retry_delay: float = 0.1      # Initial delay in seconds
retry_backoff: float = 2.0    # Backoff multiplier

# Attempts: 0.1s, 0.2s, 0.4s
```

### Health Checks

Database monitoring:

```python
health = await manager.health_check()
```

Returns:
```json
{
    "status": "healthy",
    "response_time_ms": 2.45,
    "pool": {
        "type": "QueuePool",
        "size": 20,
        "max_overflow": 40,
        "checked_out": 5
    },
    "database": "asunai"
}
```

### Async/Await

Full async support throughout:

```python
# Async context manager for automatic cleanup
async with manager.session() as session:
    # Automatic rollback on exception
    # Automatic close on exit
    pass

# Or get session directly
session = await manager.get_session()
# Remember to close
await session.close()
```

## Configuration Options

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `db_driver` | str | postgresql | Database driver |
| `db_user` | str | postgres | Database user |
| `db_password` | str | postgres | Database password |
| `db_host` | str | localhost | Database host |
| `db_port` | int | 5432 | Database port |
| `db_name` | str | asunai | Database name |
| `db_pool_size` | int | 20 | Connection pool size |
| `db_max_overflow` | int | 40 | Max overflow connections |
| `db_pool_timeout` | float | 30.0 | Pool timeout (seconds) |
| `db_pool_recycle` | int | 3600 | Connection recycle time (seconds) |
| `db_echo` | bool | false | Log SQL queries |
| `db_ssl_mode` | str | None | SSL mode: require, prefer, disable |
| `connect_timeout` | float | 10.0 | Connection timeout (seconds) |
| `statement_timeout` | int | 30000 | Statement timeout (milliseconds) |
| `retry_attempts` | int | 3 | Retry attempts |
| `retry_delay` | float | 0.1 | Initial retry delay (seconds) |
| `retry_backoff` | float | 2.0 | Retry backoff multiplier |

## Error Handling

The module handles common database errors:

```python
from sqlalchemy.exc import SQLAlchemyError

try:
    async with manager.session() as session:
        # Your code
        pass
except SQLAlchemyError as e:
    # Database-specific errors
    logger.error("Database error: %s", str(e))
except RuntimeError as e:
    # Connection not initialized
    logger.error("Connection error: %s", str(e))
```

## Logging

Configure logging to see database operations:

```python
import logging

logging.basicConfig(level=logging.INFO)
logging.getLogger("asunai_database").setLevel(logging.DEBUG)
```

## Testing

For testing with a test database:

```python
from asunai_config import Settings
from asunai_database import DatabaseConnectionManager

# Create test settings
test_settings = Settings(
    db_driver="sqlite",
    db_name=":memory:"
)

# Create manager
manager = DatabaseConnectionManager(test_settings)
await manager.initialize()

# Use in tests
async with manager.session() as session:
    # Test code
    pass

await manager.shutdown()
```

## Best Practices

1. **Always use dependency injection** in FastAPI routes
2. **Use async with** for session management
3. **Close sessions properly** to return connections to pool
4. **Monitor health checks** in production
5. **Configure appropriate pool sizes** for your workload
6. **Use SSL in production** for database connections
7. **Set reasonable timeouts** for your queries

## Production Checklist

- [ ] Configure environment variables for your database
- [ ] Set `db_echo=false` in production
- [ ] Configure appropriate pool sizes for expected load
- [ ] Enable SSL (`db_ssl_mode=require`)
- [ ] Set reasonable connection timeout
- [ ] Monitor health check endpoint
- [ ] Set up logging and monitoring
- [ ] Test failover and recovery

## License

Part of AsunAI OS. Proprietary.
