"""User repository."""

from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from asunai_database.models import User
from .base import BaseRepository


class UserRepository(BaseRepository[User]):
    """User repository."""

    def __init__(self, session: AsyncSession):
        """Initialize user repository.

        Args:
            session: Async database session
        """
        super().__init__(session, User)

    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email.

        Args:
            email: User email

        Returns:
            Optional[User]: User or None
        """
        return await self.get_first(email=email)

    async def get_by_username(self, username: str) -> Optional[User]:
        """Get user by username.

        Args:
            username: Username

        Returns:
            Optional[User]: User or None
        """
        return await self.get_first(username=username)

    async def email_exists(self, email: str) -> bool:
        """Check if email exists.

        Args:
            email: Email address

        Returns:
            bool: True if exists
        """
        return await self.exists(email=email)

    async def username_exists(self, username: str) -> bool:
        """Check if username exists.

        Args:
            username: Username

        Returns:
            bool: True if exists
        """
        return await self.exists(username=username)

    async def get_organization_users(
        self,
        organization_id: UUID,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[list[User], int]:
        """Get users in organization.

        Args:
            organization_id: Organization ID
            skip: Number of records to skip
            limit: Maximum records to return

        Returns:
            tuple[list[User], int]: Users and total count
        """
        users = await self.filter(organization_id=organization_id)
        return users[skip : skip + limit], len(users)

    async def get_active_users(
        self,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[list[User], int]:
        """Get active users.

        Args:
            skip: Number of records to skip
            limit: Maximum records to return

        Returns:
            tuple[list[User], int]: Users and total count
        """
        users = await self.filter(status="active")
        return users[skip : skip + limit], len(users)

    async def increment_failed_login_attempts(self, user_id: UUID) -> Optional[User]:
        """Increment failed login attempts.

        Args:
            user_id: User ID

        Returns:
            Optional[User]: Updated user or None
        """
        user = await self.get_by_id(user_id)
        if not user:
            return None

        user.failed_login_attempts += 1
        await self.session.flush()
        return user

    async def reset_failed_login_attempts(self, user_id: UUID) -> Optional[User]:
        """Reset failed login attempts.

        Args:
            user_id: User ID

        Returns:
            Optional[User]: Updated user or None
        """
        return await self.update(user_id, failed_login_attempts=0, locked_until=None)

    async def lock_user(self, user_id: UUID, locked_until: str) -> Optional[User]:
        """Lock user account.

        Args:
            user_id: User ID
            locked_until: Timestamp until account is locked

        Returns:
            Optional[User]: Updated user or None
        """
        return await self.update(user_id, locked_until=locked_until)

    async def unlock_user(self, user_id: UUID) -> Optional[User]:
        """Unlock user account.

        Args:
            user_id: User ID

        Returns:
            Optional[User]: Updated user or None
        """
        return await self.update(user_id, locked_until=None, failed_login_attempts=0)

    async def verify_email(self, user_id: UUID) -> Optional[User]:
        """Mark email as verified.

        Args:
            user_id: User ID

        Returns:
            Optional[User]: Updated user or None
        """
        return await self.update(user_id, is_email_verified=True)
