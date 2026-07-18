"""Exception hierarchy for AsunAI OS."""

from typing import Any, Optional


class AsunAIException(Exception):
    """Base exception for all AsunAI OS exceptions."""

    def __init__(
        self,
        message: str,
        code: str = "INTERNAL_ERROR",
        status_code: int = 500,
        details: Optional[dict[str, Any]] = None,
    ):
        """Initialize exception.

        Args:
            message: Error message
            code: Error code
            status_code: HTTP status code
            details: Additional error details
        """
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


# Authentication & Authorization


class AuthenticationException(AsunAIException):
    """Authentication failed."""

    def __init__(
        self,
        message: str = "Authentication failed",
        details: Optional[dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="AUTHENTICATION_FAILED",
            status_code=401,
            details=details,
        )


class InvalidCredentialsException(AuthenticationException):
    """Invalid credentials provided."""

    def __init__(self, details: Optional[dict[str, Any]] = None):
        super().__init__(
            message="Invalid credentials",
            details=details,
        )


class InvalidTokenException(AuthenticationException):
    """Invalid or expired token."""

    def __init__(self, details: Optional[dict[str, Any]] = None):
        super().__init__(
            message="Invalid or expired token",
            details=details,
        )


class TokenExpiredException(AuthenticationException):
    """Token has expired."""

    def __init__(self, details: Optional[dict[str, Any]] = None):
        super().__init__(
            message="Token has expired",
            details=details,
        )


class AuthorizationException(AsunAIException):
    """Authorization failed."""

    def __init__(
        self,
        message: str = "Access denied",
        details: Optional[dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="AUTHORIZATION_FAILED",
            status_code=403,
            details=details,
        )


class PermissionDeniedException(AuthorizationException):
    """Permission denied."""

    def __init__(self, details: Optional[dict[str, Any]] = None):
        super().__init__(
            message="Permission denied",
            details=details,
        )


class InsufficientPermissionsException(AuthorizationException):
    """Insufficient permissions."""

    def __init__(self, required_permission: str, details: Optional[dict[str, Any]] = None):
        super().__init__(
            message=f"Insufficient permissions: {required_permission} required",
            details=details,
        )


class AccountLockedException(AuthenticationException):
    """Account is locked."""

    def __init__(self, details: Optional[dict[str, Any]] = None):
        super().__init__(
            message="Account is locked",
            details=details,
        )


# Resource Exceptions


class ResourceException(AsunAIException):
    """Base resource exception."""

    def __init__(
        self,
        message: str,
        resource_type: str,
        status_code: int = 400,
        details: Optional[dict[str, Any]] = None,
    ):
        details = details or {}
        details["resource_type"] = resource_type
        super().__init__(
            message=message,
            code="RESOURCE_ERROR",
            status_code=status_code,
            details=details,
        )


class ResourceNotFound(ResourceException):
    """Resource not found."""

    def __init__(
        self,
        resource_type: str,
        resource_id: str,
        details: Optional[dict[str, Any]] = None,
    ):
        details = details or {}
        details["resource_id"] = resource_id
        super().__init__(
            message=f"{resource_type} not found: {resource_id}",
            resource_type=resource_type,
            status_code=404,
            details=details,
        )


class ResourceAlreadyExists(ResourceException):
    """Resource already exists."""

    def __init__(
        self,
        resource_type: str,
        identifier: str,
        details: Optional[dict[str, Any]] = None,
    ):
        details = details or {}
        details["identifier"] = identifier
        super().__init__(
            message=f"{resource_type} already exists: {identifier}",
            resource_type=resource_type,
            status_code=409,
            details=details,
        )


class InvalidResourceState(ResourceException):
    """Resource is in invalid state."""

    def __init__(
        self,
        resource_type: str,
        current_state: str,
        details: Optional[dict[str, Any]] = None,
    ):
        details = details or {}
        details["current_state"] = current_state
        super().__init__(
            message=f"{resource_type} is in invalid state: {current_state}",
            resource_type=resource_type,
            status_code=400,
            details=details,
        )


# Validation Exceptions


class ValidationException(AsunAIException):
    """Validation failed."""

    def __init__(
        self,
        message: str,
        field: Optional[str] = None,
        details: Optional[dict[str, Any]] = None,
    ):
        details = details or {}
        if field:
            details["field"] = field
        super().__init__(
            message=message,
            code="VALIDATION_ERROR",
            status_code=422,
            details=details,
        )


class InvalidInputException(ValidationException):
    """Invalid input provided."""

    def __init__(
        self,
        message: str,
        field: Optional[str] = None,
        details: Optional[dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            field=field,
            details=details,
        )


class DuplicateValueException(ValidationException):
    """Duplicate value."""

    def __init__(
        self,
        field: str,
        value: str,
        details: Optional[dict[str, Any]] = None,
    ):
        details = details or {}
        details["value"] = value
        super().__init__(
            message=f"Duplicate {field}: {value}",
            field=field,
            details=details,
        )


# Multi-tenancy Exceptions


class MultiTenancyException(AsunAIException):
    """Multi-tenancy error."""

    def __init__(
        self,
        message: str,
        tenant_id: Optional[str] = None,
        details: Optional[dict[str, Any]] = None,
    ):
        details = details or {}
        if tenant_id:
            details["tenant_id"] = tenant_id
        super().__init__(
            message=message,
            code="MULTI_TENANCY_ERROR",
            status_code=403,
            details=details,
        )


class TenantNotFound(MultiTenancyException):
    """Tenant not found."""

    def __init__(self, tenant_id: str, details: Optional[dict[str, Any]] = None):
        super().__init__(
            message=f"Tenant not found: {tenant_id}",
            tenant_id=tenant_id,
            details=details,
        )


class TenantAccessDenied(MultiTenancyException):
    """Access to tenant denied."""

    def __init__(self, tenant_id: str, details: Optional[dict[str, Any]] = None):
        super().__init__(
            message=f"Access to tenant denied: {tenant_id}",
            tenant_id=tenant_id,
            details=details,
        )


# Database Exceptions


class DatabaseException(AsunAIException):
    """Database operation failed."""

    def __init__(
        self,
        message: str,
        details: Optional[dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="DATABASE_ERROR",
            status_code=500,
            details=details,
        )


class TransactionException(DatabaseException):
    """Transaction failed."""

    def __init__(self, message: str, details: Optional[dict[str, Any]] = None):
        super().__init__(
            message=f"Transaction failed: {message}",
            details=details,
        )


# Configuration Exceptions


class ConfigurationException(AsunAIException):
    """Configuration error."""

    def __init__(
        self,
        message: str,
        details: Optional[dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="CONFIGURATION_ERROR",
            status_code=500,
            details=details,
        )


# Service Exceptions


class ServiceException(AsunAIException):
    """Service operation failed."""

    def __init__(
        self,
        message: str,
        service_name: Optional[str] = None,
        details: Optional[dict[str, Any]] = None,
    ):
        details = details or {}
        if service_name:
            details["service_name"] = service_name
        super().__init__(
            message=message,
            code="SERVICE_ERROR",
            status_code=503,
            details=details,
        )


class ExternalServiceException(ServiceException):
    """External service call failed."""

    def __init__(
        self,
        message: str,
        service_name: str,
        details: Optional[dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            service_name=service_name,
            details=details,
        )
