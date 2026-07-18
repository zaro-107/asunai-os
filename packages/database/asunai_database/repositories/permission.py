"""Permission repository."""

from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from asunai_database.models import Permission
from .base import BaseRepository


class PermissionRepository(BaseRepository[Permission]):
    """Permission repository."""

    def __init__(self, session: AsyncSession):
        """Initialize permission repository.

        Args:
            session: Async database session
        """
        super().__init__(session, Permission)

    async def get_by_resource_action(
        self,
        resource: str,
        action: str,
        organization_id: Optional[UUID] = None,
    ) -> Optional[Permission]:
        """Get permission by resource and action.

        Args:
            resource: Resource name
            action: Action name
            organization_id: Organization ID (optional for system permissions)

        Returns:
            Optional[Permission]: Permission or None
        """
        filters = {"resource": resource, "action": action}
        if organization_id:
            filters["organization_id"] = organization_id

        permissions = await self.filter(**filters)
        return permissions[0] if permissions else None

    async def get_by_resource(
        self,
        resource: str,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[list[Permission], int]:
        """Get all permissions for a resource.

        Args:
            resource: Resource name
            skip: Number of records to skip
            limit: Maximum records to return

        Returns:
            tuple[list[Permission], int]: Permissions and total count
        """
        permissions = await self.filter(resource=resource)
        return permissions[skip : skip + limit], len(permissions)

    async def get_organization_permissions(
        self,
        organization_id: UUID,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[list[Permission], int]:
        """Get permissions for organization.

        Args:
            organization_id: Organization ID
            skip: Number of records to skip
            limit: Maximum records to return

        Returns:
            tuple[list[Permission], int]: Permissions and total count
        """
        permissions = await self.filter(organization_id=organization_id)
        return permissions[skip : skip + limit], len(permissions)

    async def get_system_permissions(
        self,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[list[Permission], int]:
        """Get system permissions.

        Args:
            skip: Number of records to skip
            limit: Maximum records to return

        Returns:
            tuple[list[Permission], int]: System permissions and total count
        """
        permissions = await self.filter(is_system=True)
        return permissions[skip : skip + limit], len(permissions)

    async def permission_exists(
        self,
        resource: str,
        action: str,
        organization_id: Optional[UUID] = None,
    ) -> bool:
        """Check if permission exists.

        Args:
            resource: Resource name
            action: Action name
            organization_id: Organization ID (optional for system permissions)

        Returns:
            bool: True if exists
        """
        filters = {"resource": resource, "action": action}
        if organization_id:
            filters["organization_id"] = organization_id

        permissions = await self.filter(**filters)
        return len(permissions) > 0
