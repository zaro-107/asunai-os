"""Type definitions for AsunAI OS."""

from datetime import datetime
from typing import Annotated, NewType
from uuid import UUID

from pydantic import Field

# ID types
UserId = NewType("UserId", UUID)
OrganizationId = NewType("OrganizationId", UUID)
WorkspaceId = NewType("WorkspaceId", UUID)
RoleId = NewType("RoleId", UUID)
PermissionId = NewType("PermissionId", UUID)
SessionId = NewType("SessionId", UUID)

# Annotated types for Pydantic validation
PositiveInt = Annotated[int, Field(gt=0)]
NonNegativeInt = Annotated[int, Field(ge=0)]
PositiveFloat = Annotated[float, Field(gt=0)]
NonNegativeFloat = Annotated[float, Field(ge=0)]

# String types with validation
Email = Annotated[str, Field(min_length=3, max_length=255, pattern=r"^[\w\.-]+@[\w\.-]+\.\w+$")]
Username = Annotated[str, Field(min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_-]+$")]
Password = Annotated[str, Field(min_length=8, max_length=255)]
Slug = Annotated[str, Field(min_length=1, max_length=255, pattern=r"^[a-z0-9_-]+$")]

# Timestamp type
Timestamp = Annotated[datetime, Field(description="ISO 8601 timestamp")]

# JSON types
JSONValue = str | int | float | bool | None | dict | list
JSONObject = dict[str, JSONValue]
JSONArray = list[JSONValue]
