"""Unit of Work pattern for database operations."""

from sqlalchemy.ext.asyncio import AsyncSession

from asunai_database.repositories import (
    OrganizationRepository,
    PermissionRepository,
    RoleRepository,
    UserRepository,
    WorkspaceRepository,
)


class UnitOfWork:
    """Unit of Work for coordinating repository operations."""

    def __init__(self, session: AsyncSession):
        """Initialize Unit of Work.

        Args:
            session: Async database session
        """
        self.session = session
        self.users = UserRepository(session)
        self.organizations = OrganizationRepository(session)
        self.workspaces = WorkspaceRepository(session)
        self.roles = RoleRepository(session)
        self.permissions = PermissionRepository(session)

    async def commit(self) -> None:
        """Commit changes."""
        await self.session.commit()

    async def rollback(self) -> None:
        """Rollback changes."""
        await self.session.rollback()

    async def refresh(self, instance) -> None:
        """Refresh an instance.

        Args:
            instance: Instance to refresh
        """
        await self.session.refresh(instance)

    async def close(self) -> None:
        """Close session."""
        await self.session.close()


async def get_unit_of_work(session: AsyncSession) -> UnitOfWork:
    """Factory function to create Unit of Work.

    Args:
        session: Async database session

    Returns:
        UnitOfWork: Configured unit of work
    """
    return UnitOfWork(session)
