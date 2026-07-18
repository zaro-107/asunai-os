"""Database configuration."""

from typing import Optional
from urllib.parse import quote_plus


class DatabaseConfig:
    """Database connection configuration with async support and retry logic."""

    def __init__(
        self,
        driver: str = "postgresql",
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
            database: Database name
            pool_size: Connection pool size
            max_overflow: Maximum overflow connections
            pool_timeout: Pool timeout in seconds
            pool_recycle: Connection recycle time in seconds
            pool_pre_ping: Enable connection health checks
            echo: Enable SQL echo logging
            echo_pool: Enable pool logging
            ssl_mode: SSL mode (require, prefer, disable)
            ssl_cert_path: SSL certificate path
            ssl_key_path: SSL key path
            ssl_ca_path: SSL CA certificate path
            connect_timeout: Connection timeout in seconds
            statement_timeout: Statement timeout in milliseconds
            retry_attempts: Number of retry attempts
            retry_delay: Initial retry delay in seconds
            retry_backoff: Retry backoff multiplier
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
        self.retry_attempts = retry_attempts
        self.retry_delay = retry_delay
        self.retry_backoff = retry_backoff

    @property
    def url(self) -> str:
        """Get synchronous database connection URL."""
        if self.driver == "sqlite":
            return f"sqlite:///{self.database}"

        password_part = f":{quote_plus(self.password)}" if self.password else ""
        base_url = (
            f"{self.driver}://{quote_plus(self.user)}{password_part}@"
            f"{self.host}:{self.port}/{self.database}"
        )

        return self._add_query_params(base_url)

    @property
    def async_url(self) -> str:
        """Get asynchronous database connection URL."""
        if self.driver == "sqlite":
            return f"sqlite+aiosqlite:///{self.database}"

        driver_map = {
            "postgresql": "postgresql+asyncpg",
            "mysql": "mysql+aiomysql",
        }
        async_driver = driver_map.get(self.driver, self.driver)

        password_part = f":{quote_plus(self.password)}" if self.password else ""
        base_url = (
            f"{async_driver}://{quote_plus(self.user)}{password_part}@"
            f"{self.host}:{self.port}/{self.database}"
        )

        return self._add_query_params(base_url)

    def _add_query_params(self, base_url: str) -> str:
        """Add query parameters to database URL."""
        params = []

        if self.ssl_mode:
            params.append(f"sslmode={self.ssl_mode}")

        if self.ssl_cert_path:
            params.append(f"sslcert={self.ssl_cert_path}")

        if self.ssl_key_path:
            params.append(f"sslkey={self.ssl_key_path}")

        if self.ssl_ca_path:
            params.append(f"sslrootcert={self.ssl_ca_path}")

        if self.driver == "postgresql":
            params.append(f"connect_timeout={int(self.connect_timeout)}")
            params.append(f"statement_timeout={self.statement_timeout}")

        if params:
            return f"{base_url}?{'&'.join(params)}"

        return base_url

    def get_engine_kwargs(self) -> dict:
        """Get SQLAlchemy engine configuration."""
        return {
            "pool_size": self.pool_size,
            "max_overflow": self.max_overflow,
            "pool_timeout": self.pool_timeout,
            "pool_recycle": self.pool_recycle,
            "pool_pre_ping": self.pool_pre_ping,
            "echo": self.echo,
            "echo_pool": self.echo_pool,
        }
