"""FastAPI dependency injection for database access."""

import logging
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from asunai_database.session import DatabaseConnectionManager

logger = logging.getLogger(__name__)

_connection_manager: DatabaseConnectionManager | None = None


def set_connection_manager(manager: DatabaseConnectionManager) -> None:
    """Set the global database connection manager.

    Args:
        manager: The initialized DatabaseConnectionManager instance
    """
    global _connection_manager
    _connection_manager = manager
    logger.info("Database connection manager set globally")


def get_connection_manager() -> DatabaseConnectionManager:
    """Get the global database connection manager.

    Returns:
        DatabaseConnectionManager: The initialized connection manager

    Raises:
        RuntimeError: If connection manager not set
    """
    if _connection_manager is None:
        raise RuntimeError(
            "Database connection manager not initialized. "
            "Call set_connection_manager() during application startup."
        )
    return _connection_manager


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency for injecting database session.

    This dependency automatically manages session lifecycle including
    rollback on exceptions and proper cleanup.

    Yields:
        AsyncSession: Database session for the request

    Raises:
        RuntimeError: If connection manager not initialized

    Example:
        @app.get("/items/")
        async def get_items(session: AsyncSession = Depends(get_db_session)):
            result = await session.execute(select(Item))
            return result.scalars().all()
    """
    manager = get_connection_manager()
    async with manager.session() as session:
        yield session


async def get_db_session_no_commit() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for read-only database session without automatic commit.

    Use this for read-only operations to avoid unnecessary commits.

    Yields:
        AsyncSession: Database session for the request

    Raises:
        RuntimeError: If connection manager not initialized
    """
    manager = get_connection_manager()
    async with manager.session() as session:
        yield session
