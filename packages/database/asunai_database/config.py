"""Advanced database configuration with async URL builder, pool settings, and retry logic."""

import logging
from enum import Enum
from typing import Any, Dict, Optional
from urllib.parse import quote_plus

logger = logging.getLogger(__name__)


class DatabaseDriver(str, Enum):
    """Supported database drivers."""

    POSTGRESQL = "postgresql"
    MYSQL = "mysql"
    SQLITE = "sqlite"


class SSLMode(str, Enum):
    """SSL/TLS modes for database connections."""

    REQUIRE = "require"
    PREFER = "prefer"
    DISABLE = "disable"
    ALLOW = "allow"


class DatabaseConfig:
    """Advanced database configuration with async support and pool management."""

    def __init__(
        self,
        driver: str = DatabaseDriver.POSTGRESQL.value,
        user: str = "postgres",
        password: str = "postgres",
        host: str = "localhost",
        port: int = 5432,
        database: str = "asunai",
        pool_size: int = 20,
        max_overflow: int = 40,
        pool_timeout: float = 30.0,
        pool_recycle: int = 3600,
        pool_pre_ping: bool = True,
        echo: bool = False,
        echo_pool: bool = False,
        ssl_mode: Optional[str] = None,
        ssl_cert_path: Optional[str] = None,
        ssl_key_path: Optional[str] = None,
        ssl_ca_path: Optional[str] = None,
        connect_timeout: float = 10.0,
        statement_timeout: int = 30000,
        application_name: str = "asunai-os",
        retry_attempts: int = 3,
        retry_delay: float = 0.1,
        retry_backoff: float = 2.0,
    ):
        """Initialize database configuration.

        Args:
            driver: Database driver (postgresql, mysql, sqlite)
            user: Database user
            password: Database password
            host: Database host
            port: Database port
            database: Database name or file path for SQLite
            pool_size: Minimum number of connections to maintain
            max_overflow: Maximum overflow connections above pool_size
            pool_timeout: Timeout for getting a connection from pool (seconds)
            pool_recycle: Connection recycle time (seconds)
            pool_pre_ping: Enable connection health checks before use
            echo: Enable SQL echo logging
            echo_pool: Enable pool operation logging
            ssl_mode: SSL mode (require, prefer, disable, allow)
            ssl_cert_path: Path to SSL certificate file
            ssl_key_path: Path to SSL key file
            ssl_ca_path: Path to SSL CA certificate file
            connect_timeout: Connection timeout in seconds
            statement_timeout: Statement timeout in milliseconds
            application_name: Application name for database logs
            retry_attempts: Number of retry attempts on connection failure
            retry_delay: Initial delay between retries in seconds
            retry_backoff: Backoff multiplier for retry delays
        """
        self.driver = driver
        self.user = user
        self.password = password
        self.host = host
        self.port = port
        self.database = database
        self.pool_size = pool_size
        self.max_overflow = max_overflow
        self.pool_timeout = pool_timeout
        self.pool_recycle = pool_recycle
        self.pool_pre_ping = pool_pre_ping
        self.echo = echo
        self.echo_pool = echo_pool
        self.ssl_mode = ssl_mode
        self.ssl_cert_path = ssl_cert_path
        self.ssl_key_path = ssl_key_path
        self.ssl_ca_path = ssl_ca_path
        self.connect_timeout = connect_timeout
        self.statement_timeout = statement_timeout
        self.application_name = application_name
        self.retry_attempts = retry_attempts
        self.retry_delay = retry_delay
        self.retry_backoff = retry_backoff

        self._validate_config()

    def _validate_config(self) -> None:
        """Validate configuration parameters."""
        if self.driver not in [d.value for d in DatabaseDriver]:
            raise ValueError(f"Unsupported driver: {self.driver}")

        if self.pool_size < 1:
            raise ValueError("pool_size must be at least 1")

        if self.max_overflow < 0:
            raise ValueError("max_overflow must be non-negative")

        if self.pool_timeout <= 0:
            raise ValueError("pool_timeout must be positive")

        if self.retry_attempts < 0:
            raise ValueError("retry_attempts must be non-negative")

        if self.retry_delay < 0:
            raise ValueError("retry_delay must be non-negative")

        if self.retry_backoff < 1.0 and self.retry_backoff != 0:
            raise ValueError("retry_backoff must be >= 1.0 or 0")

    @property
    def url(self) -> str:
        """Get synchronous database connection URL.

        Returns:
            str: Database connection URL
        """
        if self.driver == DatabaseDriver.SQLITE.value:
            return f"sqlite:///{self.database}"

        password_part = f":{quote_plus(self.password)}" if self.password else ""
        base_url = (
            f"{self.driver}://{quote_plus(self.user)}{password_part}@"
            f"{self.host}:{self.port}/{self.database}"
        )

        return self._add_query_params(base_url)

    @property
    def async_url(self) -> str:
        """Get asynchronous database connection URL.

        Returns:
            str: Async database connection URL
        """
        if self.driver == DatabaseDriver.SQLITE.value:
            return f"sqlite+aiosqlite:///{self.database}"

        async_driver_map = {
            DatabaseDriver.POSTGRESQL.value: "postgresql+asyncpg",
            DatabaseDriver.MYSQL.value: "mysql+aiomysql",
        }

        async_driver = async_driver_map.get(
            self.driver, f"{self.driver}+asyncio"
        )

        password_part = f":{quote_plus(self.password)}" if self.password else ""
        base_url = (
            f"{async_driver}://{quote_plus(self.user)}{password_part}@"
            f"{self.host}:{self.port}/{self.database}"
        )

        return self._add_query_params(base_url)

    def _add_query_params(self, base_url: str) -> str:
        """Add query parameters to database URL.

        Args:
            base_url: Base URL without query parameters

        Returns:
            str: URL with query parameters
        """
        params: list[str] = []

        if self.ssl_mode:
            params.append(f"sslmode={self.ssl_mode}")

        if self.ssl_cert_path:
            params.append(f"sslcert={self.ssl_cert_path}")

        if self.ssl_key_path:
            params.append(f"sslkey={self.ssl_key_path}")

        if self.ssl_ca_path:
            params.append(f"sslrootcert={self.ssl_ca_path}")

        if self.driver == DatabaseDriver.POSTGRESQL.value:
            params.append(f"connect_timeout={int(self.connect_timeout)}")
            params.append(f"statement_timeout={self.statement_timeout}")
            params.append(f"application_name={self.application_name}")

        if params:
            return f"{base_url}?{'&'.join(params)}"

        return base_url

    def get_engine_kwargs(self) -> Dict[str, Any]:
        """Get SQLAlchemy async engine configuration.

        Returns:
            Dict[str, Any]: Engine configuration dictionary
        """
        kwargs: Dict[str, Any] = {
            "pool_size": self.pool_size,
            "max_overflow": self.max_overflow,
            "pool_timeout": self.pool_timeout,
            "pool_recycle": self.pool_recycle,
            "pool_pre_ping": self.pool_pre_ping,
            "echo": self.echo,
            "echo_pool": self.echo_pool,
        }

        if self.driver == DatabaseDriver.MYSQL.value:
            kwargs["connect_args"] = {
                "timeout": int(self.connect_timeout),
            }

        return kwargs

    def get_asyncpg_init_command(self) -> Optional[str]:
        """Get asyncpg init command for connection setup.

        Returns:
            Optional[str]: Init command string for PostgreSQL
        """
        if self.driver != DatabaseDriver.POSTGRESQL.value:
            return None

        commands = [
            f"SET statement_timeout = {self.statement_timeout}",
            f"SET application_name = '{self.application_name}'",
        ]

        return "; ".join(commands)

    def get_connection_kwargs(self) -> Dict[str, Any]:
        """Get connection-specific keyword arguments.

        Returns:
            Dict[str, Any]: Connection kwargs for create_async_engine
        """
        kwargs: Dict[str, Any] = {}

        if self.driver == DatabaseDriver.POSTGRESQL.value:
            init_command = self.get_asyncpg_init_command()
            if init_command:
                kwargs["init"] = self._create_asyncpg_init_handler(init_command)

        return kwargs

    @staticmethod
    def _create_asyncpg_init_handler(init_command: str):
        """Create asyncpg connection initialization handler.

        Args:
            init_command: SQL command to execute on connection

        Returns:
            Callable: Handler function for connection initialization
        """
        async def init_handler(conn):
            await conn.execute(init_command)

        return init_handler

    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary.

        Returns:
            Dict[str, Any]: Configuration dictionary
        """
        return {
            "driver": self.driver,
            "user": self.user,
            "host": self.host,
            "port": self.port,
            "database": self.database,
            "pool_size": self.pool_size,
            "max_overflow": self.max_overflow,
            "pool_timeout": self.pool_timeout,
            "pool_recycle": self.pool_recycle,
            "pool_pre_ping": self.pool_pre_ping,
            "echo": self.echo,
            "ssl_mode": self.ssl_mode,
            "connect_timeout": self.connect_timeout,
            "statement_timeout": self.statement_timeout,
            "retry_attempts": self.retry_attempts,
            "retry_delay": self.retry_delay,
        }

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"DatabaseConfig(driver={self.driver}, "
            f"user={self.user}, host={self.host}, "
            f"port={self.port}, database={self.database}, "
            f"pool_size={self.pool_size}, max_overflow={self.max_overflow})"
        )
