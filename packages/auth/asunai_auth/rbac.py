"""Role-Based Access Control implementation."""

from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from asunai_database.repositories import (
    UserRepository,
    RoleRepository,
    PermissionRepository,
)
from asunai_auth.interfaces import AuthorizationProvider


class RBACProvider(AuthorizationProvider):
    """Role-Based Access Control provider."""

    def __init__(self, session: AsyncSession):
        """Initialize RBAC provider.

        Args:
            session: Async database session
        """
        self.session = session
        self.users = UserRepository(session)
        self.roles = RoleRepository(session)
        self.permissions = PermissionRepository(session)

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
        user_permissions = await self.get_user_permissions(user_id, organization_id)
        return (resource, action) in user_permissions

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
        user_roles = await self.get_user_roles(user_id, organization_id)
        return role_name in user_roles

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
        user = await self.users.get_by_id(user_id)
        if not user:
            return []

        # Get user's roles
        from asunai_database.models import UserRole
        from sqlalchemy import select

        stmt = select(UserRole).where(UserRole.user_id == user_id)
        result = await self.session.execute(stmt)
        user_roles = result.scalars().all()

        if not user_roles:
            return []

        permissions = []
        for user_role in user_roles:
            role = user_role.role

            # Filter by organization if specified
            if organization_id and role.organization_id != organization_id:
                continue

            # Get all permissions for this role
            from asunai_database.models import RolePermission

            stmt = select(RolePermission).where(RolePermission.role_id == role.id)
            result = await self.session.execute(stmt)
            role_permissions = result.scalars().all()

            for role_permission in role_permissions:
                permission = role_permission.permission
                permissions.append((permission.resource, permission.action))

        return list(set(permissions))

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
        user = await self.users.get_by_id(user_id)
        if not user:
            return []

        # Get user's roles
        from asunai_database.models import UserRole
        from sqlalchemy import select

        stmt = select(UserRole).where(UserRole.user_id == user_id)
        result = await self.session.execute(stmt)
        user_roles = result.scalars().all()

        roles = []
        for user_role in user_roles:
            role = user_role.role

            # Filter by organization if specified
            if organization_id and role.organization_id != organization_id:
                continue

            roles.append(role.name)

        return roles
