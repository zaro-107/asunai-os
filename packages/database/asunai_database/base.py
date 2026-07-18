"""SQLAlchemy base models and mixins."""

from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4

from sqlalchemy import DateTime, String, Integer, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """SQLAlchemy declarative base for all models."""

    pass


class UUIDMixin:
    """Mixin providing UUID primary key."""

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)


class TimestampMixin:
    """Mixin providing created_at and updated_at timestamps."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class SoftDeleteMixin:
    """Mixin providing soft delete functionality."""

    deleted_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        index=True,
    )

    def delete(self) -> None:
        """Mark as deleted (soft delete)."""
        self.deleted_at = datetime.utcnow()

    def restore(self) -> None:
        """Restore from soft delete."""
        self.deleted_at = None

    @property
    def is_deleted(self) -> bool:
        """Check if record is soft deleted."""
        return self.deleted_at is not None


class AuditMixin:
    """Mixin providing audit fields."""

    created_by: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    updated_by: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)


class VersionMixin:
    """Mixin providing versioning support."""

    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    def increment_version(self) -> None:
        """Increment version number."""
        self.version += 1


class AuditedModel(Base, UUIDMixin, TimestampMixin, SoftDeleteMixin, AuditMixin):
    """Complete audited model with all standard fields."""

    __abstract__ = True

    def __repr__(self) -> str:
        """String representation."""
        return f"{self.__class__.__name__}(id={self.id})"
