"""Example FastAPI application with database integration.

This example demonstrates:
- Application startup/shutdown with database initialization
- Dependency injection for database sessions
- Health check endpoints
- Database operations in routes
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from asunai_config import get_settings
from asunai_database import (
    DatabaseConnectionManager,
    set_connection_manager,
    get_connection_manager,
    get_db_session,
    create_health_check,
)

# Settings from environment
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager for startup and shutdown."""
    
    # Startup
    print("📡 Initializing database connection...")
    db_manager = DatabaseConnectionManager(settings)
    
    try:
        await db_manager.initialize()
        set_connection_manager(db_manager)
        print("✓ Database connection initialized successfully")
        print(f"  - Host: {settings.database_config.host}")
        print(f"  - Port: {settings.database_config.port}")
        print(f"  - Database: {settings.database_config.database}")
        print(f"  - Pool Size: {settings.database_config.pool_size}")
    except Exception as e:
        print(f"✗ Failed to initialize database: {e}")
        raise
    
    yield
    
    # Shutdown
    print("\n📡 Shutting down database connection...")
    try:
        await db_manager.shutdown()
        print("✓ Database connection closed successfully")
    except Exception as e:
        print(f"✗ Error closing database connection: {e}")
        raise


# Create FastAPI app with lifespan
app = FastAPI(
    title="AsunAI OS API",
    version="1.0.0",
    description="Enterprise AI Operating System",
    lifespan=lifespan,
)


# ============================================================================
# Health Check Endpoints
# ============================================================================

@app.get("/health", tags=["Health"])
async def health_check():
    """Database and application health check."""
    try:
        manager = get_connection_manager()
        health_check_service = create_health_check(manager)
        result = await health_check_service.check()
        return result
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail={"status": "unhealthy", "error": str(e)}
        )


@app.get("/health/ready", tags=["Health"])
async def readiness_probe():
    """Kubernetes readiness probe endpoint."""
    try:
        manager = get_connection_manager()
        
        if not manager.is_initialized():
            raise HTTPException(
                status_code=503,
                detail="Database not initialized"
            )
        
        health_check_service = create_health_check(manager)
        is_healthy = await health_check_service.check_connection()
        
        if not is_healthy:
            raise HTTPException(
                status_code=503,
                detail="Database not healthy"
            )
        
        return {"status": "ready", "service": "asunai-api"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=str(e)
        )


@app.get("/health/live", tags=["Health"])
async def liveness_probe():
    """Kubernetes liveness probe endpoint."""
    manager = get_connection_manager()
    return {
        "status": "alive",
        "initialized": manager.is_initialized(),
        "service": "asunai-api"
    }


# ============================================================================
# Admin Endpoints
# ============================================================================

@app.get("/admin/pool-status", tags=["Admin"])
async def pool_status():
    """Get connection pool statistics (admin only)."""
    manager = get_connection_manager()
    
    if not manager.is_initialized():
        raise HTTPException(
            status_code=503,
            detail="Database not initialized"
        )
    
    return {
        "pool": await manager.get_pool_info(),
        "initialized": True,
    }


# ============================================================================
# Example Routes
# ============================================================================

@app.get("/", tags=["Root"])
async def root():
    """Root endpoint."""
    return {
        "service": "AsunAI OS API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/info", tags=["Info"])
async def get_info(session: AsyncSession = Depends(get_db_session)):
    """Example endpoint that uses database session.
    
    The session is automatically injected and managed.
    """
    # In a real application, you would:
    # result = await session.execute(select(SomeModel))
    # items = result.scalars().all()
    
    manager = get_connection_manager()
    health = await manager.health_check()
    
    return {
        "message": "API is operational",
        "database": {
            "status": health["status"],
            "response_time_ms": health["response_time_ms"],
            "pool": health["pool"],
        },
    }


# ============================================================================
# Error Handlers
# ============================================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions."""
    return {
        "error": exc.detail,
        "status_code": exc.status_code,
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "example_app:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug,
        log_level=settings.log_level.lower(),
    )
