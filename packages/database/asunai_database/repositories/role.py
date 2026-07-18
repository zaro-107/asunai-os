"""Role repository."""

from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from asunai_database.models import Role
from .base import BaseRepository


class RoleRepository(BaseRepository[Role]):
    """Role repository."""

    def __init__(self, session: AsyncSession):
        """Initialize role repository.

        Args:
            session: Async database session
        """
        super().__init__(session, Role)

    async def get_by_name(
        self,
        organization_id: UUID,
        name: str,
    ) -> Optional[Role]:
        """Get role by organization and name.

        Args:
            organization_id: Organization ID
            name: Role name

        Returns:
            Optional[Role]: Role or None
        """
        roles = await self.filter(
            organization_id=organization_id,
            name=name,
        )
        return roles[0] if roles else None

    async def name_exists(
        self,
        organization_id: UUID,
        name: str,
    ) -> bool:
        """Check if role name exists in organization.

        Args:
            organization_id: Organization ID
            name: Role name

        Returns:
            bool: True if exists
        """
        roles = await self.filter(
            organization_id=organization_id,
            name=name,
        )
        return len(roles) > 0

    async def get_organization_roles(
        self,
        organization_id: UUID,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[list[Role], int]:
        """Get roles in organization.

        Args:
            organization_id: Organization ID
            skip: Number of records to skip
            limit: Maximum records to return

        Returns:
            tuple[list[Role], int]: Roles and total count
        """
        roles = await self.filter(organization_id=organization_id)
        return roles[skip : skip + limit], len(roles)

    async def get_system_roles(
        self,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[list[Role], int]:
        """Get system roles.

        Args:
            skip: Number of records to skip
            limit: Maximum records to return

        Returns:
            tuple[list[Role], int]: System roles and total count
        """
        roles = await self.filter(is_system=True)
        return roles[skip : skip + limit], len(roles)

    async def get_default_role(
        self,
        organization_id: UUID,
    ) -> Optional[Role]:
        """Get default role for organization.

        Args:
            organization_id: Organization ID

        Returns:
            Optional[Role]: Default role or None
        """
        roles = await self.filter(
            organization_id=organization_id,
            is_default=True,
        )
        return roles[0] if roles else None
