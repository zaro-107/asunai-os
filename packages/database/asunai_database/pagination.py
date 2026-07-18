"""Pagination utilities for database queries."""

import math
from typing import Generic, Optional, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class PaginationParams(BaseModel):
    """Pagination parameters."""

    page: int = Field(ge=1, default=1, description="Page number (1-indexed)")
    limit: int = Field(ge=1, le=1000, default=20, description="Items per page")

    @property
    def offset(self) -> int:
        """Calculate offset from page and limit.

        Returns:
            int: Number of records to skip
        """
        return (self.page - 1) * self.limit

    @property
    def skip(self) -> int:
        """Alias for offset.

        Returns:
            int: Number of records to skip
        """
        return self.offset


class PageMetadata(BaseModel):
    """Metadata for paginated results."""

    page: int = Field(description="Current page number")
    limit: int = Field(description="Items per page")
    total: int = Field(description="Total number of items")
    page_count: int = Field(description="Total number of pages")
    has_next: bool = Field(description="Whether there is a next page")
    has_previous: bool = Field(description="Whether there is a previous page")
    offset: int = Field(description="Number of items skipped")

    @classmethod
    def calculate(
        cls,
        page: int,
        limit: int,
        total: int,
    ) -> "PageMetadata":
        """Calculate page metadata.

        Args:
            page: Current page number
            limit: Items per page
            total: Total number of items

        Returns:
            PageMetadata: Calculated metadata
        """
        page_count = math.ceil(total / limit) if limit > 0 else 0
        offset = (page - 1) * limit

        return cls(
            page=page,
            limit=limit,
            total=total,
            page_count=page_count,
            has_next=page < page_count,
            has_previous=page > 1,
            offset=offset,
        )


class PaginatedResponse(BaseModel, Generic[T]):
    """Generic paginated response."""

    items: list[T] = Field(description="Items in the current page")
    metadata: PageMetadata = Field(description="Pagination metadata")

    class Config:
        """Pydantic config."""

        arbitrary_types_allowed = True


class CursorPaginationParams(BaseModel):
    """Cursor-based pagination parameters."""

    cursor: Optional[str] = Field(
        None,
        description="Cursor for next page",
    )
    limit: int = Field(
        ge=1,
        le=1000,
        default=20,
        description="Items per page",
    )


class CursorPageMetadata(BaseModel):
    """Metadata for cursor-paginated results."""

    limit: int = Field(description="Items per page")
    has_next: bool = Field(description="Whether there is a next page")
    next_cursor: Optional[str] = Field(
        None,
        description="Cursor for next page",
    )
    count: int = Field(description="Number of items in current page")


class CursorPaginatedResponse(BaseModel, Generic[T]):
    """Generic cursor-paginated response."""

    items: list[T] = Field(description="Items in the current page")
    metadata: CursorPageMetadata = Field(description="Pagination metadata")

    class Config:
        """Pydantic config."""

        arbitrary_types_allowed = True


class SortOrder(str):
    """Sort order options."""

    ASC = "asc"
    DESC = "desc"


class SortParams(BaseModel):
    """Sort parameters."""

    sort_by: Optional[str] = Field(None, description="Field to sort by")
    sort_order: SortOrder = Field(
        default=SortOrder.ASC,
        description="Sort direction",
    )


def encode_cursor(value: str) -> str:
    """Encode cursor value.

    Args:
        value: Value to encode

    Returns:
        str: Encoded cursor
    """
    import base64

    return base64.b64encode(value.encode()).decode()


def decode_cursor(cursor: str) -> str:
    """Decode cursor value.

    Args:
        cursor: Cursor to decode

    Returns:
        str: Decoded value

    Raises:
        ValueError: If cursor is invalid
    """
    import base64

    try:
        return base64.b64decode(cursor.encode()).decode()
    except Exception as e:
        raise ValueError(f"Invalid cursor: {cursor}") from e


def create_cursor_from_id(item_id: str) -> str:
    """Create cursor from item ID.

    Args:
        item_id: Item ID

    Returns:
        str: Encoded cursor
    """
    return encode_cursor(item_id)


def get_id_from_cursor(cursor: str) -> str:
    """Extract item ID from cursor.

    Args:
        cursor: Cursor string

    Returns:
        str: Item ID

    Raises:
        ValueError: If cursor is invalid
    """
    return decode_cursor(cursor)
