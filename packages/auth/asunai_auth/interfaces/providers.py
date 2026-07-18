"""Abstract provider interfaces for authentication."""

from abc import ABC, abstractmethod
from typing import Optional
from uuid import UUID


class PasswordHashProvider(ABC):
    """Interface for password hashing."""

    @abstractmethod
    def hash_password(self, password: str) -> str:
        """Hash a password.

        Args:
            password: Plain password

        Returns:
            str: Hashed password
        """
        pass

    @abstractmethod
    def verify_password(self, password: str, password_hash: str) -> bool:
        """Verify password against hash.

        Args:
            password: Plain password
            password_hash: Hashed password

        Returns:
            bool: True if password matches
        """
        pass


class TokenProvider(ABC):
    """Interface for token management."""

    @abstractmethod
    def create_access_token(self, user_id: UUID, data: dict) -> str:
        """Create access token.

        Args:
            user_id: User ID
            data: Token data

        Returns:
            str: Access token
        """
        pass

    @abstractmethod
    def create_refresh_token(self, user_id: UUID) -> str:
        """Create refresh token.

        Args:
            user_id: User ID

        Returns:
            str: Refresh token
        """
        pass

    @abstractmethod
    def verify_token(self, token: str) -> dict:
        """Verify and decode token.

        Args:
            token: Token string

        Returns:
            dict: Decoded token data

        Raises:
            InvalidTokenException: If token is invalid
        """
        pass

    @abstractmethod
    def get_token_user_id(self, token: str) -> UUID:
        """Get user ID from token.

        Args:
            token: Token string

        Returns:
            UUID: User ID

        Raises:
            InvalidTokenException: If token is invalid
        """
        pass


class AuthorizationProvider(ABC):
    """Interface for authorization checks."""

    @abstractmethod
    async def has_permission(
        self,
        user_id: UUID,
        resource: str,
        action: str,
        organization_id: Optional[UUID] = None,
    ) -> bool:
        """Check if user has permission.

        Args:
            user_id: User ID
            resource: Resource name
            action: Action name
            organization_id: Organization ID (optional)

        Returns:
            bool: True if user has permission
        """
        pass

    @abstractmethod
    async def has_role(
        self,
        user_id: UUID,
        role_name: str,
        organization_id: Optional[UUID] = None,
    ) -> bool:
        """Check if user has role.

        Args:
            user_id: User ID
            role_name: Role name
            organization_id: Organization ID (optional)

        Returns:
            bool: True if user has role
        """
        pass

    @abstractmethod
    async def get_user_permissions(
        self,
        user_id: UUID,
        organization_id: Optional[UUID] = None,
    ) -> list[tuple[str, str]]:
        """Get all permissions for user.

        Args:
            user_id: User ID
            organization_id: Organization ID (optional)

        Returns:
            list[tuple[str, str]]: List of (resource, action) tuples
        """
        pass

    @abstractmethod
    async def get_user_roles(
        self,
        user_id: UUID,
        organization_id: Optional[UUID] = None,
    ) -> list[str]:
        """Get all roles for user.

        Args:
            user_id: User ID
            organization_id: Organization ID (optional)

        Returns:
            list[str]: List of role names
        """
        pass
