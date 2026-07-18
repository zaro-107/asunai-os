"""Workspace repository."""

from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from asunai_database.models import Workspace
from .base import BaseRepository


class WorkspaceRepository(BaseRepository[Workspace]):
    """Workspace repository."""

    def __init__(self, session: AsyncSession):
        """Initialize workspace repository.

        Args:
            session: Async database session
        """
        super().__init__(session, Workspace)

    async def get_by_slug(
        self,
        organization_id: UUID,
        slug: str,
    ) -> Optional[Workspace]:
        """Get workspace by organization and slug.

        Args:
            organization_id: Organization ID
            slug: Workspace slug

        Returns:
            Optional[Workspace]: Workspace or None
        """
        workspaces = await self.filter(
            organization_id=organization_id,
            slug=slug,
        )
        return workspaces[0] if workspaces else None

    async def slug_exists(
        self,
        organization_id: UUID,
        slug: str,
    ) -> bool:
        """Check if slug exists in organization.

        Args:
            organization_id: Organization ID
            slug: Workspace slug

        Returns:
            bool: True if exists
        """
        workspaces = await self.filter(
            organization_id=organization_id,
            slug=slug,
        )
        return len(workspaces) > 0

    async def get_organization_workspaces(
        self,
        organization_id: UUID,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[list[Workspace], int]:
        """Get workspaces in organization.

        Args:
            organization_id: Organization ID
            skip: Number of records to skip
            limit: Maximum records to return

        Returns:
            tuple[list[Workspace], int]: Workspaces and total count
        """
        workspaces = await self.filter(organization_id=organization_id)
        return workspaces[skip : skip + limit], len(workspaces)

    async def get_default_workspace(
        self,
        organization_id: UUID,
    ) -> Optional[Workspace]:
        """Get default workspace for organization.

        Args:
            organization_id: Organization ID

        Returns:
            Optional[Workspace]: Default workspace or None
        """
        workspaces = await self.filter(
            organization_id=organization_id,
            is_default=True,
        )
        return workspaces[0] if workspaces else None

    async def set_default_workspace(
        self,
        organization_id: UUID,
        workspace_id: UUID,
    ) -> Optional[Workspace]:
        """Set default workspace for organization.

        Args:
            organization_id: Organization ID
            workspace_id: Workspace ID

        Returns:
            Optional[Workspace]: Updated workspace or None
        """
        # Reset all workspaces in organization
        workspaces = await self.filter(organization_id=organization_id)
        for ws in workspaces:
            ws.is_default = False

        # Set the specified workspace as default
        workspace = await self.update(workspace_id, is_default=True)
        await self.session.flush()
        return workspace

    async def get_active_workspaces(
        self,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[list[Workspace], int]:
        """Get active workspaces.

        Args:
            skip: Number of records to skip
            limit: Maximum records to return

        Returns:
            tuple[list[Workspace], int]: Workspaces and total count
        """
        workspaces = await self.filter(status="active")
        return workspaces[skip : skip + limit], len(workspaces)

    async def update_member_count(
        self,
        workspace_id: UUID,
        count: int,
    ) -> Optional[Workspace]:
        """Update workspace member count.

        Args:
            workspace_id: Workspace ID
            count: New member count

        Returns:
            Optional[Workspace]: Updated workspace or None
        """
        return await self.update(workspace_id, member_count=count)
