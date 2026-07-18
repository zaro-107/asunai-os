"""Asynchronous database session management and connection pool."""

import asyncio
import logging
import time
from contextlib import asynccontextmanager
from typing import Any, AsyncGenerator, Optional

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool, QueuePool

from asunai_config import Settings

logger = logging.getLogger(__name__)


class DatabaseConnectionManager:
    """Manages async database connections with pooling, retry logic, and health checks."""

    def __init__(self, settings: Settings):
        """Initialize database connection manager.

        Args:
            settings: Application settings containing database configuration

        Raises:
            ValueError: If settings are invalid
        """
        if not settings:
            raise ValueError("Settings cannot be None")

        self.settings = settings
        self.engine: Optional[AsyncEngine] = None
        self.session_factory: Optional[async_sessionmaker] = None
        self._is_initialized = False
        self._health_check_interval = 300

    async def initialize(self) -> None:
        """Initialize async database engine and session factory.

        Creates the SQLAlchemy async engine with connection pooling,
        configures the async session factory, and verifies connectivity.

        Raises:
            RuntimeError: If engine creation or health check fails
            Exception: If database connection cannot be established
        """
        if self._is_initialized:
            logger.warning("Database connection manager already initialized, skipping")
            return

        try:
            logger.info(
                "Initializing database connection to %s:%d/%s",
                self.settings.database_config.host,
                self.settings.database_config.port,
                self.settings.database_config.database,
            )

            engine_kwargs = self._build_engine_kwargs()
            connect_args = self._build_connect_args()

            if connect_args:
                engine_kwargs["connect_args"] = connect_args

            self.engine = create_async_engine(
                self.settings.database_config.async_url,
                **engine_kwargs,
            )

            self.session_factory = async_sessionmaker(
                self.engine,
                class_=AsyncSession,
                expire_on_commit=False,
                autoflush=False,
                autocommit=False,
            )

            await self._verify_connection()
            self._is_initialized = True
            logger.info("Database connection manager initialized successfully")

        except Exception as e:
            logger.error("Failed to initialize database connection: %s", str(e))
            if self.engine:
                await self.engine.dispose()
            raise

    async def shutdown(self) -> None:
        """Shut down database connections gracefully.

        Closes all connections in the pool and disposes of the engine.
        """
        if self.engine is None:
            logger.debug("Engine not initialized, skipping shutdown")
            return

        try:
            logger.info("Shutting down database connections")
            await self.engine.dispose()
            self._is_initialized = False
            logger.info("Database connections closed successfully")
        except Exception as e:
            logger.error("Error during database shutdown: %s", str(e))
            raise

    async def _verify_connection(self, max_retries: Optional[int] = None) -> None:
        """Verify database connection with retry logic.

        Args:
            max_retries: Maximum retry attempts (uses config if None)

        Raises:
            RuntimeError: If connection cannot be established after retries
        """
        if self.engine is None:
            raise RuntimeError("Engine not initialized")

        max_retries = max_retries or self.settings.database_config.retry_attempts
        delay = self.settings.database_config.retry_delay
        last_error: Optional[Exception] = None

        for attempt in range(max_retries):
            try:
                async with self.engine.begin() as conn:
                    await conn.execute(self._get_health_check_query())
                logger.info("Database connection verified on attempt %d", attempt + 1)
                return
            except Exception as e:
                last_error = e
                if attempt < max_retries - 1:
                    logger.warning(
                        "Connection attempt %d failed: %s. Retrying in %.2fs...",
                        attempt + 1,
                        str(e),
                        delay,
                    )
                    await asyncio.sleep(delay)
                    delay *= self.settings.database_config.retry_backoff
                else:
                    logger.error("All %d connection attempts failed", max_retries)

        raise RuntimeError(
            f"Failed to connect to database after {max_retries} attempts"
        ) from last_error

    def _build_engine_kwargs(self) -> dict[str, Any]:
        """Build SQLAlchemy engine configuration kwargs.

        Returns:
            dict[str, Any]: Engine configuration
        """
        db_config = self.settings.database_config
        kwargs: dict[str, Any] = {
            "pool_size": db_config.pool_size,
            "max_overflow": db_config.max_overflow,
            "pool_timeout": db_config.pool_timeout,
            "pool_recycle": db_config.pool_recycle,
            "pool_pre_ping": db_config.pool_pre_ping,
            "echo": db_config.echo,
            "echo_pool": db_config.echo_pool,
        }

        if db_config.driver == "sqlite":
            kwargs["poolclass"] = NullPool
        else:
            kwargs["poolclass"] = QueuePool

        return kwargs

    def _build_connect_args(self) -> dict[str, Any]:
        """Build database-specific connection arguments.

        Returns:
            dict[str, Any]: Connection arguments for asyncpg or other drivers
        """
        db_config = self.settings.database_config

        if db_config.driver != "postgresql":
            return {}

        connect_args: dict[str, Any] = {
            "timeout": int(db_config.connect_timeout),
            "command_timeout": int(db_config.connect_timeout),
        }

        if db_config.ssl_mode and db_config.ssl_mode != "disable":
            connect_args["ssl"] = db_config.ssl_mode

        if db_config.ssl_cert_path:
            connect_args["ssl_certfile"] = db_config.ssl_cert_path

        if db_config.ssl_key_path:
            connect_args["ssl_keyfile"] = db_config.ssl_key_path

        if db_config.ssl_ca_path:
            connect_args["ssl_ca_certs"] = db_config.ssl_ca_path

        return connect_args

    def _get_health_check_query(self):
        """Get health check query for the database.

        Returns:
            SQLAlchemy text expression
        """
        return text("SELECT 1")

    @asynccontextmanager
    async def session(self) -> AsyncGenerator[AsyncSession, None]:
        """Get an async database session with automatic rollback on error.

        Yields:
            AsyncSession: Database session

        Raises:
            RuntimeError: If connection manager not initialized
        """
        if not self._is_initialized or self.session_factory is None:
            raise RuntimeError("Database connection manager not initialized. Call initialize() first.")

        async with self.session_factory() as session:
            try:
                yield session
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()

    async def get_session(self) -> AsyncSession:
        """Create a new async database session.

        Returns:
            AsyncSession: Database session

        Raises:
            RuntimeError: If connection manager not initialized
        """
        if not self._is_initialized or self.session_factory is None:
            raise RuntimeError("Database connection manager not initialized. Call initialize() first.")

        return self.session_factory()

    async def health_check(self) -> dict[str, Any]:
        """Perform database health check.

        Returns:
            dict[str, Any]: Health check results

        Raises:
            RuntimeError: If engine not initialized
        """
        if self.engine is None:
            raise RuntimeError("Engine not initialized")

        try:
            start_time = time.time()
            async with self.engine.begin() as conn:
                await conn.execute(self._get_health_check_query())
            elapsed_time = time.time() - start_time

            pool_status = self._get_pool_status()

            return {
                "status": "healthy",
                "response_time_ms": round(elapsed_time * 1000, 2),
                "pool": pool_status,
                "database": self.settings.database_config.database,
            }
        except Exception as e:
            logger.error("Health check failed: %s", str(e))
            return {
                "status": "unhealthy",
                "error": str(e),
                "database": self.settings.database_config.database,
            }

    def _get_pool_status(self) -> dict[str, Any]:
        """Get connection pool status.

        Returns:
            dict[str, Any]: Pool statistics
        """
        if self.engine is None:
            return {}

        pool = self.engine.pool

        if isinstance(pool, QueuePool):
            return {
                "type": "QueuePool",
                "size": self.settings.database_config.pool_size,
                "max_overflow": self.settings.database_config.max_overflow,
                "checked_out": pool.checkedout(),
            }
        elif isinstance(pool, NullPool):
            return {
                "type": "NullPool",
            }
        else:
            return {
                "type": str(type(pool).__name__),
            }

    async def get_pool_info(self) -> dict[str, Any]:
        """Get detailed connection pool information.

        Returns:
            dict[str, Any]: Pool information and statistics
        """
        return self._get_pool_status()

    def is_initialized(self) -> bool:
        """Check if connection manager is initialized.

        Returns:
            bool: True if initialized and ready
        """
        return self._is_initialized

    def __repr__(self) -> str:
        """String representation."""
        status = "initialized" if self._is_initialized else "not_initialized"
        return (
            f"DatabaseConnectionManager(status={status}, "
            f"database={self.settings.database_config.database})"
        )


import asyncio


async def get_database_session(
    connection_manager: DatabaseConnectionManager,
) -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency for database session injection.

    Args:
        connection_manager: The initialized database connection manager

    Yields:
        AsyncSession: Database session for the request

    Raises:
        RuntimeError: If connection manager not initialized
    """
    async with connection_manager.session() as session:
        yield session
