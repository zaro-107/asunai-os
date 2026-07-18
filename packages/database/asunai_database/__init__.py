"""AsunAI Database Models and ORM Package."""

from .base import AuditedModel, Base
from .dependencies import (
    get_connection_manager,
    get_db_session,
    get_db_session_no_commit,
    set_connection_manager,
)
from .health import DatabaseHealthCheck, create_health_check
from .pagination import (
    CursorPageMetadata,
    CursorPaginatedResponse,
    CursorPaginationParams,
    PageMetadata,
    PaginatedResponse,
    PaginationParams,
    SortOrder,
    SortParams,
)
from .session import DatabaseConnectionManager, get_database_session

__version__ = "0.1.0"

__all__ = [
    # Base models
    "Base",
    "AuditedModel",
    # Connection management
    "DatabaseConnectionManager",
    "get_database_session",
    "set_connection_manager",
    "get_connection_manager",
    # FastAPI dependencies
    "get_db_session",
    "get_db_session_no_commit",
    # Health checks
    "DatabaseHealthCheck",
    "create_health_check",
    # Pagination
    "PaginationParams",
    "PageMetadata",
    "PaginatedResponse",
    "CursorPaginationParams",
    "CursorPageMetadata",
    "CursorPaginatedResponse",
    "SortOrder",
    "SortParams",
]
