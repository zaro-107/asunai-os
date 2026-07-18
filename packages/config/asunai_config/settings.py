"""Application settings and configuration management."""

from typing import Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings

from .database import DatabaseConfig
from .environments import Environment
from .security import SecurityConfig


class Settings(BaseSettings):
    """Application settings."""

    # Environment
    environment: Environment = Field(
        default=Environment.LOCAL,
        description="Application environment",
    )
    debug: bool = Field(
        default=False,
        description="Enable debug mode",
    )
    log_level: str = Field(
        default="INFO",
        description="Logging level",
    )

    # API
    api_title: str = Field(
        default="AsunAI OS API",
        description="API title",
    )
    api_version: str = Field(
        default="1.0.0",
        description="API version",
    )
    api_description: str = Field(
        default="Enterprise AI Operating System API",
        description="API description",
    )
    api_host: str = Field(
        default="0.0.0.0",
        description="API host",
    )
    api_port: int = Field(
        default=8000,
        description="API port",
    )
    api_root_path: str = Field(
        default="",
        description="API root path",
    )

    # Database
    db_driver: str = Field(
        default="postgresql",
        description="Database driver",
    )
    db_user: str = Field(
        default="postgres",
        description="Database user",
    )
    db_password: str = Field(
        default="postgres",
        description="Database password",
    )
    db_host: str = Field(
        default="localhost",
        description="Database host",
    )
    db_port: int = Field(
        default=5432,
        description="Database port",
    )
    db_name: str = Field(
        default="asunai",
        description="Database name",
    )
    db_pool_size: int = Field(
        default=20,
        description="Connection pool size",
    )
    db_max_overflow: int = Field(
        default=40,
        description="Maximum overflow connections",
    )
    db_echo: bool = Field(
        default=False,
        description="Enable SQL echo",
    )
    db_ssl_mode: Optional[str] = Field(
        default=None,
        description="SSL mode for database connection",
    )

    # Security
    secret_key: str = Field(
        default="your-secret-key-change-in-production",
        description="Secret key for signing",
    )
    jwt_algorithm: str = Field(
        default="HS256",
        description="JWT algorithm",
    )
    jwt_expiration_minutes: int = Field(
        default=30,
        description="JWT expiration in minutes",
    )
    refresh_token_expiration_days: int = Field(
        default=7,
        description="Refresh token expiration in days",
    )
    password_min_length: int = Field(
        default=8,
        description="Minimum password length",
    )
    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:3000"],
        description="CORS allowed origins",
    )
    max_login_attempts: int = Field(
        default=5,
        description="Maximum login attempts",
    )
    lockout_duration_minutes: int = Field(
        default=15,
        description="Account lockout duration",
    )
    enable_rate_limiting: bool = Field(
        default=True,
        description="Enable rate limiting",
    )
    rate_limit_requests: int = Field(
        default=100,
        description="Rate limit request count",
    )

    # Redis
    redis_url: str = Field(
        default="redis://localhost:6379/0",
        description="Redis URL",
    )
    redis_enabled: bool = Field(
        default=False,
        description="Enable Redis",
    )

    # Logging
    log_format: str = Field(
        default="json",
        description="Log format (json or text)",
    )
    sentry_dsn: Optional[str] = Field(
        default=None,
        description="Sentry DSN for error tracking",
    )

    # Feature flags
    enable_swagger_ui: bool = Field(
        default=True,
        description="Enable Swagger UI",
    )
    enable_redoc: bool = Field(
        default=True,
        description="Enable ReDoc",
    )

    class Config:
        """Pydantic config."""

        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

    @field_validator("environment", mode="before")
    @classmethod
    def validate_environment(cls, v: str) -> Environment:
        """Validate environment."""
        if isinstance(v, Environment):
            return v
        return Environment(v.lower())

    @field_validator("log_level", mode="before")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate log level."""
        valid_levels = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")
        v_upper = v.upper()
        if v_upper not in valid_levels:
            raise ValueError(f"Invalid log level: {v}")
        return v_upper

    @field_validator("password_min_length")
    @classmethod
    def validate_password_min_length(cls, v: int) -> int:
        """Validate password minimum length."""
        if v < 6:
            raise ValueError("Password minimum length must be at least 6")
        if v > 128:
            raise ValueError("Password minimum length cannot exceed 128")
        return v

    @field_validator("jwt_expiration_minutes")
    @classmethod
    def validate_jwt_expiration(cls, v: int) -> int:
        """Validate JWT expiration."""
        if v < 1:
            raise ValueError("JWT expiration must be at least 1 minute")
        if v > 10080:  # 7 days
            raise ValueError("JWT expiration cannot exceed 10080 minutes (7 days)")
        return v

    @field_validator("api_port")
    @classmethod
    def validate_api_port(cls, v: int) -> int:
        """Validate API port."""
        if v < 1 or v > 65535:
            raise ValueError("Port must be between 1 and 65535")
        return v

    @field_validator("db_pool_size")
    @classmethod
    def validate_db_pool_size(cls, v: int) -> int:
        """Validate database pool size."""
        if v < 1 or v > 100:
            raise ValueError("Pool size must be between 1 and 100")
        return v

    @field_validator("secret_key")
    @classmethod
    def validate_secret_key(cls, v: str) -> str:
        """Validate secret key."""
        if len(v) < 32:
            raise ValueError("Secret key must be at least 32 characters long")
        return v

    @property
    def database_config(self) -> DatabaseConfig:
        """Get database configuration."""
        return DatabaseConfig(
            driver=self.db_driver,
            user=self.db_user,
            password=self.db_password,
            host=self.db_host,
            port=self.db_port,
            database=self.db_name,
            pool_size=self.db_pool_size,
            max_overflow=self.db_max_overflow,
            echo=self.db_echo,
            ssl_mode=self.db_ssl_mode,
        )

    @property
    def security_config(self) -> SecurityConfig:
        """Get security configuration."""
        return SecurityConfig(
            secret_key=self.secret_key,
            jwt_algorithm=self.jwt_algorithm,
            jwt_expiration_minutes=self.jwt_expiration_minutes,
            refresh_token_expiration_days=self.refresh_token_expiration_days,
            password_min_length=self.password_min_length,
            cors_origins=self.cors_origins,
            max_login_attempts=self.max_login_attempts,
            lockout_duration_minutes=self.lockout_duration_minutes,
            enable_rate_limiting=self.enable_rate_limiting,
            rate_limit_requests=self.rate_limit_requests,
        )


def get_settings() -> Settings:
    """Get application settings instance."""
    return Settings()
