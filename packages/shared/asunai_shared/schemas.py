"""Base Pydantic schemas for API responses and requests."""

from datetime import datetime
from typing import Any, Generic, Optional, TypeVar

from pydantic import BaseModel, Field, ConfigDict

T = TypeVar("T")


class BaseSchema(BaseModel):
    """Base schema with common configuration."""

    model_config = ConfigDict(
        from_attributes=True,
        json_encoders={datetime: lambda v: v.isoformat()},
    )


class TimestampedSchema(BaseSchema):
    """Schema with timestamp fields."""

    created_at: datetime = Field(description="Creation timestamp")
    updated_at: datetime = Field(description="Last update timestamp")


class AuditedSchema(TimestampedSchema):
    """Schema with audit fields."""

    created_by: str = Field(description="User who created the resource")
    updated_by: Optional[str] = Field(default=None, description="User who last updated the resource")


class PaginationParams(BaseSchema):
    """Pagination parameters."""

    page: int = Field(default=1, ge=1, description="Page number")
    page_size: int = Field(default=20, ge=1, le=100, description="Items per page")
    sort_by: Optional[str] = Field(default=None, description="Sort field")
    sort_order: Optional[str] = Field(
        default="asc",
        pattern="^(asc|desc)$",
        description="Sort order",
    )


class PaginatedResponse(BaseSchema, Generic[T]):
    """Paginated response wrapper."""

    data: list[T] = Field(description="Response data")
    total: int = Field(description="Total items count")
    page: int = Field(description="Current page")
    page_size: int = Field(description="Items per page")
    total_pages: int = Field(description="Total pages")
    has_next: bool = Field(description="Has next page")
    has_previous: bool = Field(description="Has previous page")

    def __init__(self, data: list[T], total: int, page: int, page_size: int, **kwargs):
        """Initialize paginated response."""
        total_pages = (total + page_size - 1) // page_size
        super().__init__(
            data=data,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
            has_next=page < total_pages,
            has_previous=page > 1,
            **kwargs,
        )


class SuccessResponse(BaseSchema, Generic[T]):
    """Success response wrapper."""

    success: bool = Field(default=True, description="Operation success status")
    data: T = Field(description="Response data")
    message: str = Field(default="Success", description="Success message")


class ErrorResponse(BaseSchema):
    """Error response wrapper."""

    success: bool = Field(default=False, description="Operation success status")
    error: str = Field(description="Error message")
    code: str = Field(description="Error code")
    status_code: int = Field(description="HTTP status code")
    details: Optional[dict[str, Any]] = Field(default=None, description="Error details")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Error timestamp")


class HealthCheckResponse(BaseSchema):
    """Health check response."""

    status: str = Field(description="Health status")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Check timestamp")
    version: str = Field(description="API version")
    environment: str = Field(description="Environment name")
    database: str = Field(default="unknown", description="Database status")
    redis: str = Field(default="unknown", description="Redis status")


class IdResponse(BaseSchema):
    """Response with just an ID."""

    id: str = Field(description="Resource ID")


class CountResponse(BaseSchema):
    """Response with count."""

    count: int = Field(ge=0, description="Count")


class MessageResponse(BaseSchema):
    """Response with just a message."""

    message: str = Field(description="Response message")


class BatchOperationResponse(BaseSchema):
    """Response for batch operations."""

    total: int = Field(description="Total items processed")
    successful: int = Field(description="Successfully processed items")
    failed: int = Field(description="Failed items")
    errors: list[dict[str, Any]] = Field(default_factory=list, description="Error details")
