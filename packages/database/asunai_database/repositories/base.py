"""Base repository with CRUD operations."""

from typing import Generic, Optional, Type, TypeVar
from uuid import UUID

from sqlalchemy import select, func, desc, asc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from asunai_database.base import AuditedModel

T = TypeVar("T", bound=AuditedModel)


class BaseRepository(Generic[T]):
    """Base repository with CRUD operations."""

    def __init__(self, session: AsyncSession, model_class: Type[T]):
        """Initialize repository.

        Args:
            session: Async database session
            model_class: Model class
        """
        self.session = session
        self.model_class = model_class

    async def create(self, **kwargs) -> T:
        """Create a new record.

        Args:
            **kwargs: Model attributes

        Returns:
            T: Created record
        """
        instance = self.model_class(**kwargs)
        self.session.add(instance)
        await self.session.flush()
        return instance

    async def get_by_id(self, id: UUID) -> Optional[T]:
        """Get record by ID.

        Args:
            id: Record ID

        Returns:
            Optional[T]: Record or None
        """
        stmt = select(self.model_class).where(self.model_class.id == id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_all(
        self,
        skip: int = 0,
        limit: int = 20,
        sort_by: Optional[str] = None,
        sort_order: str = "asc",
    ) -> tuple[list[T], int]:
        """Get all records with pagination.

        Args:
            skip: Number of records to skip
            limit: Maximum records to return
            sort_by: Field to sort by
            sort_order: Sort direction (asc or desc)

        Returns:
            tuple[list[T], int]: Records and total count
        """
        # Get total count
        count_stmt = select(func.count(self.model_class.id))
        count_result = await self.session.execute(count_stmt)
        total = count_result.scalar()

        # Build query
        stmt = select(self.model_class)

        # Add sorting
        if sort_by and hasattr(self.model_class, sort_by):
            sort_col = getattr(self.model_class, sort_by)
            if sort_order.lower() == "desc":
                stmt = stmt.order_by(desc(sort_col))
            else:
                stmt = stmt.order_by(asc(sort_col))

        # Apply pagination
        stmt = stmt.offset(skip).limit(limit)

        result = await self.session.execute(stmt)
        return result.scalars().all(), total

    async def update(self, id: UUID, **kwargs) -> Optional[T]:
        """Update a record.

        Args:
            id: Record ID
            **kwargs: Fields to update

        Returns:
            Optional[T]: Updated record or None
        """
        instance = await self.get_by_id(id)
        if not instance:
            return None

        for key, value in kwargs.items():
            if hasattr(instance, key):
                setattr(instance, key, value)

        await self.session.flush()
        return instance

    async def delete(self, id: UUID) -> bool:
        """Delete a record.

        Args:
            id: Record ID

        Returns:
            bool: True if deleted, False if not found
        """
        instance = await self.get_by_id(id)
        if not instance:
            return False

        await self.session.delete(instance)
        await self.session.flush()
        return True

    async def exists(self, **kwargs) -> bool:
        """Check if record exists.

        Args:
            **kwargs: Filter criteria

        Returns:
            bool: True if exists
        """
        stmt = select(func.count(self.model_class.id))

        for key, value in kwargs.items():
            if hasattr(self.model_class, key):
                col = getattr(self.model_class, key)
                stmt = stmt.where(col == value)

        result = await self.session.execute(stmt)
        count = result.scalar()
        return count > 0

    async def filter(
        self,
        **kwargs,
    ) -> list[T]:
        """Filter records.

        Args:
            **kwargs: Filter criteria

        Returns:
            list[T]: Matching records
        """
        stmt = select(self.model_class)

        for key, value in kwargs.items():
            if hasattr(self.model_class, key):
                col = getattr(self.model_class, key)
                stmt = stmt.where(col == value)

        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_first(self, **kwargs) -> Optional[T]:
        """Get first matching record.

        Args:
            **kwargs: Filter criteria

        Returns:
            Optional[T]: First matching record or None
        """
        stmt = select(self.model_class)

        for key, value in kwargs.items():
            if hasattr(self.model_class, key):
                col = getattr(self.model_class, key)
                stmt = stmt.where(col == value)

        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def count(self, **kwargs) -> int:
        """Count records matching criteria.

        Args:
            **kwargs: Filter criteria

        Returns:
            int: Count of matching records
        """
        stmt = select(func.count(self.model_class.id))

        for key, value in kwargs.items():
            if hasattr(self.model_class, key):
                col = getattr(self.model_class, key)
                stmt = stmt.where(col == value)

        result = await self.session.execute(stmt)
        return result.scalar()

    async def bulk_create(self, items: list[T]) -> list[T]:
        """Create multiple records.

        Args:
            items: List of items to create

        Returns:
            list[T]: Created records
        """
        self.session.add_all(items)
        await self.session.flush()
        return items
