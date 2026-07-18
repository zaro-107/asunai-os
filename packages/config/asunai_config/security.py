"""Security configuration."""

from datetime import timedelta
from typing import Optional


class SecurityConfig:
    """Security configuration."""

    def __init__(
        self,
        secret_key: str,
        jwt_algorithm: str = "HS256",
        jwt_expiration_minutes: int = 30,
        refresh_token_expiration_days: int = 7,
        password_min_length: int = 8,
        password_require_uppercase: bool = True,
        password_require_lowercase: bool = True,
        password_require_digits: bool = True,
        password_require_special: bool = True,
        cors_origins: Optional[list[str]] = None,
        cors_allow_credentials: bool = True,
        cors_allow_methods: Optional[list[str]] = None,
        cors_allow_headers: Optional[list[str]] = None,
        max_login_attempts: int = 5,
        lockout_duration_minutes: int = 15,
        session_timeout_minutes: int = 480,
        enable_rate_limiting: bool = True,
        rate_limit_requests: int = 100,
        rate_limit_window_seconds: int = 60,
    ):
        """Initialize security configuration.

        Args:
            secret_key: Secret key for signing
            jwt_algorithm: JWT algorithm
            jwt_expiration_minutes: JWT token expiration
            refresh_token_expiration_days: Refresh token expiration
            password_min_length: Minimum password length
            password_require_uppercase: Require uppercase letters
            password_require_lowercase: Require lowercase letters
            password_require_digits: Require digits
            password_require_special: Require special characters
            cors_origins: CORS allowed origins
            cors_allow_credentials: Allow CORS credentials
            cors_allow_methods: CORS allowed methods
            cors_allow_headers: CORS allowed headers
            max_login_attempts: Max login attempts before lockout
            lockout_duration_minutes: Account lockout duration
            session_timeout_minutes: Session timeout
            enable_rate_limiting: Enable rate limiting
            rate_limit_requests: Rate limit request count
            rate_limit_window_seconds: Rate limit window
        """
        self.secret_key = secret_key
        self.jwt_algorithm = jwt_algorithm
        self.jwt_expiration_minutes = jwt_expiration_minutes
        self.refresh_token_expiration_days = refresh_token_expiration_days
        self.password_min_length = password_min_length
        self.password_require_uppercase = password_require_uppercase
        self.password_require_lowercase = password_require_lowercase
        self.password_require_digits = password_require_digits
        self.password_require_special = password_require_special
        self.cors_origins = cors_origins or ["http://localhost:3000"]
        self.cors_allow_credentials = cors_allow_credentials
        self.cors_allow_methods = cors_allow_methods or [
            "GET",
            "POST",
            "PUT",
            "DELETE",
            "PATCH",
            "OPTIONS",
        ]
        self.cors_allow_headers = cors_allow_headers or [
            "Content-Type",
            "Authorization",
        ]
        self.max_login_attempts = max_login_attempts
        self.lockout_duration_minutes = lockout_duration_minutes
        self.session_timeout_minutes = session_timeout_minutes
        self.enable_rate_limiting = enable_rate_limiting
        self.rate_limit_requests = rate_limit_requests
        self.rate_limit_window_seconds = rate_limit_window_seconds

    @property
    def jwt_expiration(self) -> timedelta:
        """Get JWT expiration as timedelta."""
        return timedelta(minutes=self.jwt_expiration_minutes)

    @property
    def refresh_token_expiration(self) -> timedelta:
        """Get refresh token expiration as timedelta."""
        return timedelta(days=self.refresh_token_expiration_days)

    @property
    def lockout_duration(self) -> timedelta:
        """Get lockout duration as timedelta."""
        return timedelta(minutes=self.lockout_duration_minutes)

    @property
    def session_timeout(self) -> timedelta:
        """Get session timeout as timedelta."""
        return timedelta(minutes=self.session_timeout_minutes)
