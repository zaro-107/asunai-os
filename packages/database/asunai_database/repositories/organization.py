"""Organization repository."""

from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from asunai_database.models import Organization
from .base import BaseRepository


class OrganizationRepository(BaseRepository[Organization]):
    """Organization repository."""

    def __init__(self, session: AsyncSession):
        """Initialize organization repository.

        Args:
            session: Async database session
        """
        super().__init__(session, Organization)

    async def get_by_slug(self, slug: str) -> Optional[Organization]:
        """Get organization by slug.

        Args:
            slug: Organization slug

        Returns:
            Optional[Organization]: Organization or None
        """
        return await self.get_first(slug=slug)

    async def slug_exists(self, slug: str) -> bool:
        """Check if slug exists.

        Args:
            slug: Organization slug

        Returns:
            bool: True if exists
        """
        return await self.exists(slug=slug)

    async def get_user_organizations(
        self,
        user_id: UUID,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[list[Organization], int]:
        """Get organizations for a user.

        Args:
            user_id: User ID
            skip: Number of records to skip
            limit: Maximum records to return

        Returns:
            tuple[list[Organization], int]: Organizations and total count
        """
        # This would typically use a join with the user_organizations table
        # For now, returning organizations owned by the user
        orgs = await self.filter(owner_id=str(user_id))
        return orgs[skip : skip + limit], len(orgs)

    async def get_active_organizations(
        self,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[list[Organization], int]:
        """Get active organizations.

        Args:
            skip: Number of records to skip
            limit: Maximum records to return

        Returns:
            tuple[list[Organization], int]: Organizations and total count
        """
        orgs = await self.filter(status="active")
        return orgs[skip : skip + limit], len(orgs)

    async def update_status(
        self,
        organization_id: UUID,
        status: str,
    ) -> Optional[Organization]:
        """Update organization status.

        Args:
            organization_id: Organization ID
            status: New status

        Returns:
            Optional[Organization]: Updated organization or None
        """
        return await self.update(organization_id, status=status)
