"""Authentication service."""

from datetime import datetime, timedelta
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from asunai_shared import (
    InvalidCredentialsException,
    InvalidTokenException,
    TokenExpiredException,
    AccountLockedException,
    DuplicateValueException,
    ResourceNotFound,
)
from asunai_database.repositories import UserRepository
from asunai_database.models import Session as SessionModel
from asunai_auth.password import BcryptPasswordHasher
from asunai_auth.jwt import JWTTokenProvider
from asunai_config import SecurityConfig


class AuthenticationService:
    """Authentication service."""

    def __init__(
        self,
        session: AsyncSession,
        security_config: SecurityConfig,
        password_hasher: Optional[BcryptPasswordHasher] = None,
        token_provider: Optional[JWTTokenProvider] = None,
    ):
        """Initialize authentication service.

        Args:
            session: Async database session
            security_config: Security configuration
            password_hasher: Password hasher (creates default if None)
            token_provider: Token provider (creates default if None)
        """
        self.session = session
        self.security_config = security_config
        self.users = UserRepository(session)
        self.password_hasher = password_hasher or BcryptPasswordHasher()
        self.token_provider = token_provider or JWTTokenProvider(
            secret_key=security_config.secret_key,
            algorithm=security_config.jwt_algorithm,
            access_token_expire_minutes=security_config.jwt_expiration_minutes,
            refresh_token_expire_days=security_config.refresh_token_expiration_days,
        )

    async def register_user(
        self,
        email: str,
        username: str,
        password: str,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        organization_id: Optional[UUID] = None,
    ) -> dict:
        """Register new user.

        Args:
            email: User email
            username: Username
            password: Plain password
            first_name: First name
            last_name: Last name
            organization_id: Organization ID

        Returns:
            dict: User data

        Raises:
            DuplicateValueException: If email or username exists
        """
        # Check if email exists
        if await self.users.email_exists(email):
            raise DuplicateValueException("email", email)

        # Check if username exists
        if await self.users.username_exists(username):
            raise DuplicateValueException("username", username)

        # Hash password
        password_hash = self.password_hasher.hash_password(password)

        # Create user
        user = await self.users.create(
            email=email,
            username=username,
            password_hash=password_hash,
            first_name=first_name,
            last_name=last_name,
            organization_id=organization_id,
            status="active",
        )

        await self.session.flush()

        return {
            "id": str(user.id),
            "email": user.email,
            "username": user.username,
            "first_name": user.first_name,
            "last_name": user.last_name,
        }

    async def authenticate(
        self,
        email: str,
        password: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> dict:
        """Authenticate user and create session.

        Args:
            email: User email
            password: Plain password
            ip_address: Client IP address
            user_agent: Client user agent

        Returns:
            dict: Access token, refresh token, and user data

        Raises:
            InvalidCredentialsException: If credentials are invalid
            AccountLockedException: If account is locked
        """
        # Get user by email
        user = await self.users.get_by_email(email)
        if not user:
            raise InvalidCredentialsException()

        # Check if account is locked
        if user.locked_until:
            locked_until = datetime.fromisoformat(user.locked_until)
            if locked_until > datetime.utcnow():
                raise AccountLockedException()
            else:
                # Unlock if lockout period has passed
                await self.users.unlock_user(user.id)

        # Verify password
        if not self.password_hasher.verify_password(password, user.password_hash):
            # Increment failed login attempts
            user = await self.users.increment_failed_login_attempts(user.id)

            # Lock account if max attempts exceeded
            if user.failed_login_attempts >= self.security_config.max_login_attempts:
                locked_until = (
                    datetime.utcnow()
                    + timedelta(minutes=self.security_config.lockout_duration_minutes)
                )
                await self.users.lock_user(user.id, locked_until.isoformat())

            await self.session.flush()
            raise InvalidCredentialsException()

        # Reset failed login attempts
        await self.users.reset_failed_login_attempts(user.id)

        # Create session
        access_token = self.token_provider.create_access_token(user.id)
        refresh_token = self.token_provider.create_refresh_token(user.id)

        session = await self.session.create(
            user_id=user.id,
            token=access_token,
            status="active",
            expires_at=datetime.utcnow()
            + timedelta(minutes=self.security_config.jwt_expiration_minutes),
            ip_address=ip_address,
            user_agent=user_agent,
        )

        await self.session.flush()

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": {
                "id": str(user.id),
                "email": user.email,
                "username": user.username,
                "first_name": user.first_name,
                "last_name": user.last_name,
            },
        }

    async def refresh_access_token(self, refresh_token: str) -> dict:
        """Refresh access token.

        Args:
            refresh_token: Refresh token

        Returns:
            dict: New access token

        Raises:
            InvalidTokenException: If token is invalid
            TokenExpiredException: If token is expired
        """
        try:
            payload = self.token_provider.verify_token(refresh_token)
        except TokenExpiredException:
            raise TokenExpiredException()
        except InvalidTokenException:
            raise InvalidTokenException()

        user_id = UUID(payload.get("user_id"))
        user = await self.users.get_by_id(user_id)
        if not user:
            raise ResourceNotFound("User", str(user_id))

        access_token = self.token_provider.create_access_token(user_id)

        return {
            "access_token": access_token,
            "token_type": "bearer",
        }

    async def logout(self, session_id: UUID) -> None:
        """Logout user by revoking session.

        Args:
            session_id: Session ID
        """
        # This would be implemented with a session repository
        # For now, it's a placeholder
        pass

    async def verify_password_strength(self, password: str) -> tuple[bool, list[str]]:
        """Verify password meets requirements.

        Args:
            password: Password to verify

        Returns:
            tuple[bool, list[str]]: (is_valid, list of errors)
        """
        errors = []

        if len(password) < self.security_config.password_min_length:
            errors.append(
                f"Password must be at least {self.security_config.password_min_length} characters"
            )

        if self.security_config.password_require_uppercase and not any(c.isupper() for c in password):
            errors.append("Password must contain uppercase letters")

        if self.security_config.password_require_lowercase and not any(c.islower() for c in password):
            errors.append("Password must contain lowercase letters")

        if self.security_config.password_require_digits and not any(c.isdigit() for c in password):
            errors.append("Password must contain digits")

        if self.security_config.password_require_special and not any(c in "!@#$%^&*" for c in password):
            errors.append("Password must contain special characters (!@#$%^&*)")

        return len(errors) == 0, errors
