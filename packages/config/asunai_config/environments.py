"""Environment enumeration and configuration."""

from enum import Enum


class Environment(str, Enum):
    """Application environment."""

    LOCAL = "local"
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"
    TESTING = "testing"

    def is_production(self) -> bool:
        """Check if production environment."""
        return self == Environment.PRODUCTION

    def is_development(self) -> bool:
        """Check if development environment."""
        return self in (Environment.LOCAL, Environment.DEVELOPMENT)

    def is_testing(self) -> bool:
        """Check if testing environment."""
        return self == Environment.TESTING

    def debug_enabled(self) -> bool:
        """Check if debug mode should be enabled."""
        return not self.is_production()
