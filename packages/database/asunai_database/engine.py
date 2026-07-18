"""Async database engine factory and connection pool management."""

import asyncio
import logging
from enum import Enum
from typing import Any, Callable, Optional

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine
from sqlalchemy.pool import NullPool, QueuePool

logger = logging.getLogger(__name__)


class DatabaseDriver(str, Enum):
    """Supported database drivers."""

    POSTGRESQL = "postgresql"
    MYSQL = "mysql"
    SQLITE = "sqlite"



class AsyncEngineFactory:
    """Factory for creating and managing async database engines."""

    def __init__(self, config: "DatabaseConfig"):
        """Initialize engine factory.

        Args:
            config: Database configuration
        """
        self.config = config
        self.engine: Optional[AsyncEngine] = None

        if not hasattr(self.config, 'retry_attempts'):
            self.config.retry_attempts = 3
        if not hasattr(self.config, 'retry_delay'):
            self.config.retry_delay = 0.1
        if not hasattr(self.config, 'retry_backoff'):
            self.config.retry_backoff = 2.0

    async def create_engine(
        self,
        init_command: Optional[Callable] = None,
    ) -> AsyncEngine:
        """Create async database engine.

        Args:
            init_command: Optional initialization command handler

        Returns:
            AsyncEngine: Configured async engine
        """
        engine_kwargs = self.config.get_engine_kwargs()

        if self.config.driver == DatabaseDriver.SQLITE.value:
            engine_kwargs["poolclass"] = NullPool
        else:
            engine_kwargs["poolclass"] = QueuePool

        connect_args = self._build_connect_args()
        if connect_args:
            engine_kwargs["connect_args"] = connect_args

        if init_command is not None:
            engine_kwargs["init"] = init_command

        try:
            self.engine = create_async_engine(
                self.config.async_url,
                **engine_kwargs,
            )
            logger.info(
                "Async engine created: %s (pool_size=%d, max_overflow=%d)",
                self.config.driver,
                self.config.pool_size,
                self.config.max_overflow,
            )
            return self.engine
        except Exception as e:
            logger.error("Failed to create async engine: %s", str(e))
            raise

    def _build_connect_args(self) -> dict[str, Any]:
        """Build connection-specific arguments.

        Returns:
            dict[str, Any]: Connection arguments
        """
        connect_args: dict[str, Any] = {}

        if self.config.driver == DatabaseDriver.POSTGRESQL.value:
            connect_args.update(self._build_postgres_connect_args())
        elif self.config.driver == DatabaseDriver.MYSQL.value:
            connect_args.update(self._build_mysql_connect_args())

        return connect_args

    def _build_postgres_connect_args(self) -> dict[str, Any]:
        """Build PostgreSQL-specific connection arguments.

        Returns:
            dict[str, Any]: PostgreSQL connection arguments
        """
        args: dict[str, Any] = {
            "timeout": int(self.config.connect_timeout),
            "command_timeout": int(self.config.connect_timeout),
            "ssl": self.config.ssl_mode != "disable" if self.config.ssl_mode else None,
        }

        if self.config.ssl_cert_path:
            args["ssl_certfile"] = self.config.ssl_cert_path

        if self.config.ssl_key_path:
            args["ssl_keyfile"] = self.config.ssl_key_path

        if self.config.ssl_ca_path:
            args["ssl_ca_certs"] = self.config.ssl_ca_path

        return {k: v for k, v in args.items() if v is not None}

    def _build_mysql_connect_args(self) -> dict[str, Any]:
        """Build MySQL-specific connection arguments.

        Returns:
            dict[str, Any]: MySQL connection arguments
        """
        args: dict[str, Any] = {
            "timeout": int(self.config.connect_timeout),
        }

        if self.config.ssl_mode == "require":
            args["ssl_verify_cert"] = True
            args["ssl_verify_identity"] = True

        if self.config.ssl_ca_path:
            args["ssl_ca"] = self.config.ssl_ca_path

        return {k: v for k, v in args.items() if v is not None}

    async def dispose(self) -> None:
        """Dispose of the engine and close all connections.

        Raises:
            RuntimeError: If engine not initialized
        """
        if self.engine is None:
            raise RuntimeError("Engine not initialized")

        try:
            await self.engine.dispose()
            logger.info("Engine disposed and connections closed")
        except Exception as e:
            logger.error("Error disposing engine: %s", str(e))
            raise

    async def execute_health_check(self) -> bool:
        """Execute database health check.

        Returns:
            bool: True if database is accessible

        Raises:
            RuntimeError: If engine not initialized
        """
        if self.engine is None:
            raise RuntimeError("Engine not initialized")

        try:
            async with self.engine.begin() as conn:
                await conn.execute(
                    self._get_health_check_query()
                )
            return True
        except Exception as e:
            logger.error("Health check failed: %s", str(e))
            return False

    def _get_health_check_query(self):
        """Get health check query for database driver.

        Returns:
            SQLAlchemy text expression
        """
        return text("SELECT 1")

    async def get_pool_status(self) -> dict[str, Any]:
        """Get connection pool status.

        Returns:
            dict[str, Any]: Pool statistics

        Raises:
            RuntimeError: If engine not initialized
        """
        if self.engine is None:
            raise RuntimeError("Engine not initialized")

        pool = self.engine.pool

        if isinstance(pool, QueuePool):
            return {
                "pool_type": "QueuePool",
                "pool_size": self.config.pool_size,
                "max_overflow": self.config.max_overflow,
                "checked_out": pool.checkedout(),
                "queue_size": pool._queue.qsize() if hasattr(pool._queue, "qsize") else None,
            }
        else:
            return {
                "pool_type": "NullPool",
                "pool_size": self.config.pool_size,
                "max_overflow": self.config.max_overflow,
            }

    async def get_connection_with_retry(
        self,
        max_retries: Optional[int] = None,
    ) -> AsyncSession:
        """Get database connection with retry logic.

        Args:
            max_retries: Maximum retry attempts (defaults to config.retry_attempts)

        Returns:
            AsyncSession: Database session

        Raises:
            RuntimeError: If engine not initialized
            Exception: If connection fails after all retries
        """
        if self.engine is None:
            raise RuntimeError("Engine not initialized")

        max_retries = max_retries or self.config.retry_attempts
        delay = self.config.retry_delay

        last_error: Optional[Exception] = None

        for attempt in range(max_retries):
            try:
                async with self.engine.begin() as conn:
                    await conn.execute(
                        self._get_health_check_query()
                    )
                logger.debug(
                    "Connection established on attempt %d",
                    attempt + 1,
                )
                return AsyncSession(self.engine)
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
                    delay *= self.config.retry_backoff
                else:
                    logger.error(
                        "All %d connection attempts failed",
                        max_retries,
                    )

        raise Exception(
            f"Failed to connect after {max_retries} attempts"
        ) from last_error

    def __repr__(self) -> str:
        """String representation."""
        return f"AsyncEngineFactory(config={self.config})"


def create_engine_factory(config: DatabaseConfig) -> AsyncEngineFactory:
    """Factory function to create engine factory.

    Args:
        config: Database configuration

    Returns:
        AsyncEngineFactory: Configured engine factory
    """
    return AsyncEngineFactory(config)
