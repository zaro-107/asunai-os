# Database Integration Guide

Complete guide to integrating the asynchronous database layer into FastAPI applications.

## Table of Contents

1. [Setup](#setup)
2. [Application Integration](#application-integration)
3. [Using Sessions](#using-sessions)
4. [Health Checks](#health-checks)
5. [Advanced Configuration](#advanced-configuration)
6. [Troubleshooting](#troubleshooting)

## Setup

### Step 1: Install Dependencies

```bash
pip install asunai-database asunai-config
```

### Step 2: Environment Configuration

Create `.env` file:

```env
# Application
ENVIRONMENT=development
DEBUG=true
LOG_LEVEL=INFO

# Database Connection
DB_DRIVER=postgresql
DB_USER=postgres
DB_PASSWORD=yourpassword
DB_HOST=localhost
DB_PORT=5432
DB_NAME=asunai_dev

# Connection Pool
DB_POOL_SIZE=20
DB_MAX_OVERFLOW=40
DB_ECHO=false

# SSL (production only)
DB_SSL_MODE=prefer

# Retry Configuration
RETRY_ATTEMPTS=3
```

## Application Integration

### Basic FastAPI App

```python
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from asunai_config import get_settings
from asunai_database import (
    DatabaseConnectionManager,
    set_connection_manager,
    get_connection_manager,
    get_db_session,
    create_health_check,
)

# Get settings
settings = get_settings()

# Create global connection manager variable
db_manager: DatabaseConnectionManager | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context manager."""
    global db_manager
    
    # Startup
    db_manager = DatabaseConnectionManager(settings)
    await db_manager.initialize()
    set_connection_manager(db_manager)
    print("✓ Database connected")
    
    yield
    
    # Shutdown
    await db_manager.shutdown()
    print("✓ Database disconnected")


app = FastAPI(
    title="AsunAI API",
    version="1.0.0",
    lifespan=lifespan
)


# Health check endpoint
@app.get("/health")
async def health_check():
    """Database and application health check."""
    manager = get_connection_manager()
    health_check_service = create_health_check(manager)
    return await health_check_service.check()


# Example route
@app.get("/items")
async def get_items(session: AsyncSession = Depends(get_db_session)):
    """Get all items from database."""
    from sqlalchemy import select
    
    # Your models here
    # result = await session.execute(select(Item))
    # return result.scalars().all()
    
    return {"items": []}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

## Using Sessions

### Context Manager (Recommended)

```python
from asunai_database import get_connection_manager

async def process_data():
    """Process data with automatic session management."""
    manager = get_connection_manager()
    
    # Automatic rollback on exception, automatic close
    async with manager.session() as session:
        # Your database operations
        pass
```

### FastAPI Dependency Injection

```python
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from asunai_database import get_db_session

@app.post("/items")
async def create_item(
    item_data: ItemSchema,
    session: AsyncSession = Depends(get_db_session)
):
    """Create item using injected session."""
    # Session is automatically managed
    # Automatic rollback and close on exit
    pass
```

### Manual Session Management

```python
from asunai_database import get_connection_manager

async def manual_session_usage():
    """Manual session management (use only if needed)."""
    manager = get_connection_manager()
    
    session = await manager.get_session()
    try:
        # Your database operations
        await session.commit()
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()
```

## Health Checks

### Simple Health Endpoint

```python
from fastapi import HTTPException
from asunai_database import get_connection_manager, create_health_check

@app.get("/health/db")
async def database_health():
    """Check database health."""
    try:
        manager = get_connection_manager()
        health_check = create_health_check(manager)
        result = await health_check.check()
        
        if result["status"] == "healthy":
            return result
        else:
            raise HTTPException(status_code=503, detail=result)
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail={"status": "unhealthy", "error": str(e)}
        )


@app.get("/health/ready")
async def readiness_check():
    """Kubernetes readiness probe."""
    manager = get_connection_manager()
    
    if not manager.is_initialized():
        raise HTTPException(status_code=503, detail="Database not ready")
    
    health_check = create_health_check(manager)
    is_healthy = await health_check.check_connection()
    
    if is_healthy:
        return {"status": "ready"}
    else:
        raise HTTPException(status_code=503, detail="Database not ready")


@app.get("/health/live")
async def liveness_check():
    """Kubernetes liveness probe."""
    manager = get_connection_manager()
    
    return {
        "status": "alive",
        "initialized": manager.is_initialized()
    }
```

### Monitoring Pool Usage

```python
@app.get("/admin/pool-status")
async def pool_status():
    """Get connection pool statistics."""
    manager = get_connection_manager()
    return await manager.get_pool_info()
```

## Advanced Configuration

### Custom Connection Timeout

```python
from asunai_config import Settings
from asunai_database import DatabaseConnectionManager

settings = Settings(
    db_host="remote-db.example.com",
    connect_timeout=20.0,  # 20 second timeout
)

manager = DatabaseConnectionManager(settings)
await manager.initialize()
```

### Large Connection Pool

```python
settings = Settings(
    db_pool_size=50,        # Maintain 50 connections
    db_max_overflow=100,    # Allow up to 100 additional connections
    db_pool_timeout=60.0,   # Wait up to 60 seconds for available connection
)
```

### Aggressive Retry

```python
settings = Settings(
    retry_attempts=5,       # 5 total attempts
    retry_delay=0.5,        # Start with 0.5 seconds
    retry_backoff=1.5,      # Increase by 1.5x: 0.5s, 0.75s, 1.125s, 1.6875s
)
```

### SSL Configuration

```python
settings = Settings(
    db_ssl_mode="require",           # Require SSL
    db_ssl_cert_path="/path/to/client-cert.pem",
    db_ssl_key_path="/path/to/client-key.pem",
    db_ssl_ca_path="/path/to/ca-cert.pem",
)
```

## Troubleshooting

### Connection Refused

**Error:** `ConnectionRefusedError: [Errno 111] Connection refused`

**Solution:**
1. Check database is running: `psql -U postgres`
2. Verify host and port: `DB_HOST=localhost DB_PORT=5432`
3. Check credentials: `DB_USER=postgres DB_PASSWORD=...`

### Connection Pool Exhausted

**Error:** `QueuePool limit exceeded for connection`

**Solution:**
1. Increase pool size: `DB_POOL_SIZE=50`
2. Ensure sessions are closed properly
3. Check for session leaks in code
4. Monitor with: `GET /admin/pool-status`

### Timeout Waiting for Connection

**Error:** `TimeoutError: QueuePool timeout exceeded`

**Solution:**
1. Increase pool timeout: `DB_POOL_TIMEOUT=60.0`
2. Increase pool size: `DB_POOL_SIZE=50`
3. Check for long-running queries

### SSL Connection Error

**Error:** `SSL: CERTIFICATE_VERIFY_FAILED`

**Solution:**
1. Verify certificate path: `DB_SSL_CA_PATH=/path/to/ca.pem`
2. Check SSL mode: `DB_SSL_MODE=prefer` or `require`
3. Ensure certificates are PEM format

### Connection Not Initialized

**Error:** `RuntimeError: Database connection manager not initialized`

**Solution:**
1. Call `await manager.initialize()` before use
2. Call `set_connection_manager(manager)` in startup
3. Ensure startup events run before routes

### Database Not Found

**Error:** `postgresql.exc.ProgrammingError: database "asunai" does not exist`

**Solution:**
1. Create database: `createdb -U postgres asunai`
2. Or change database name: `DB_NAME=postgres`

## Performance Tips

### 1. Connection Pool Sizing

- **Development:** `pool_size=5, max_overflow=10`
- **Production:** `pool_size=20, max_overflow=40`
- **High Load:** `pool_size=50, max_overflow=100`

### 2. Query Optimization

```python
# Use async context manager
async with manager.session() as session:
    # All queries in one session
    result1 = await session.execute(query1)
    result2 = await session.execute(query2)
    # Single commit for both
```

### 3. Connection Recycling

PostgreSQL closes idle connections after `idle_in_transaction_session_timeout`:

```python
# Recycle connections before timeout
db_pool_recycle=3600  # 1 hour
```

### 4. Monitoring

```python
# Check pool usage
pool_info = await manager.get_pool_info()
checked_out = pool_info["checked_out"]
pool_size = pool_info["size"]

# Alert if usage > 80%
if checked_out / pool_size > 0.8:
    logger.warning("High pool usage: %d/%d", checked_out, pool_size)
```

## Testing

### Test with In-Memory SQLite

```python
import pytest
from asunai_config import Settings
from asunai_database import DatabaseConnectionManager

@pytest.fixture
async def db_manager():
    """Create test database manager."""
    settings = Settings(
        db_driver="sqlite",
        db_name=":memory:"
    )
    
    manager = DatabaseConnectionManager(settings)
    await manager.initialize()
    
    yield manager
    
    await manager.shutdown()


@pytest.mark.asyncio
async def test_database_connection(db_manager):
    """Test database connection."""
    assert db_manager.is_initialized()
    health = await db_manager.health_check()
    assert health["status"] == "healthy"
```

## Further Resources

- [SQLAlchemy Async Documentation](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html)
- [FastAPI Dependency Injection](https://fastapi.tiangolo.com/tutorial/dependencies/)
- [PostgreSQL Connection Pooling](https://www.postgresql.org/docs/current/runtime-config-connection.html)
- [AsyncPG Documentation](https://magicstack.github.io/asyncpg/)
