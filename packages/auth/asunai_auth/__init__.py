"""AsunAI Authentication and Authorization Package."""

from .interfaces import (
    AuthorizationProvider,
    PasswordHashProvider,
    TokenProvider,
)
from .jwt import JWTTokenProvider
from .password import BcryptPasswordHasher
from .rbac import RBACProvider
from .service import AuthenticationService

__version__ = "0.1.0"

__all__ = [
    # Interfaces
    "PasswordHashProvider",
    "TokenProvider",
    "AuthorizationProvider",
    # Implementations
    "BcryptPasswordHasher",
    "JWTTokenProvider",
    "RBACProvider",
    "AuthenticationService",
]
