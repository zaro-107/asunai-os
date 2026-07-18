"""Database health check service."""

import logging
from typing import Any

from asunai_database.session import DatabaseConnectionManager

logger = logging.getLogger(__name__)


class DatabaseHealthCheck:
    """Service for checking database health and status."""

    def __init__(self, connection_manager: DatabaseConnectionManager):
        """Initialize health check service.

        Args:
            connection_manager: The database connection manager
        """
        self.connection_manager = connection_manager

    async def check(self) -> dict[str, Any]:
        """Perform a database health check.

        Returns:
            dict[str, Any]: Health check results with status, response time, and pool info

        Example:
            {
                "status": "healthy",
                "response_time_ms": 2.45,
                "pool": {"type": "QueuePool", "size": 20, ...},
                "database": "asunai"
            }
        """
        return await self.connection_manager.health_check()

    async def check_connection(self) -> bool:
        """Quick check if database connection is working.

        Returns:
            bool: True if connection successful, False otherwise
        """
        try:
            health = await self.check()
            return health.get("status") == "healthy"
        except Exception as e:
            logger.error("Connection check failed: %s", str(e))
            return False

    async def get_pool_status(self) -> dict[str, Any]:
        """Get connection pool status.

        Returns:
            dict[str, Any]: Pool statistics and configuration
        """
        return await self.connection_manager.get_pool_info()

    def is_initialized(self) -> bool:
        """Check if database connection is initialized.

        Returns:
            bool: True if initialized and ready
        """
        return self.connection_manager.is_initialized()


def create_health_check(connection_manager: DatabaseConnectionManager) -> DatabaseHealthCheck:
    """Factory function to create health check service.

    Args:
        connection_manager: The database connection manager

    Returns:
        DatabaseHealthCheck: Configured health check service
    """
    return DatabaseHealthCheck(connection_manager)
