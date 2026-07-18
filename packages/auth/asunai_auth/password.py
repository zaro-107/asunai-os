"""Password hashing implementation using bcrypt."""

from bcrypt import checkpw, hashpw, gensalt

from asunai_auth.interfaces import PasswordHashProvider


class BcryptPasswordHasher(PasswordHashProvider):
    """Bcrypt password hashing provider."""

    def __init__(self, rounds: int = 12):
        """Initialize password hasher.

        Args:
            rounds: Number of rounds for bcrypt
        """
        self.rounds = rounds

    def hash_password(self, password: str) -> str:
        """Hash a password using bcrypt.

        Args:
            password: Plain password

        Returns:
            str: Hashed password
        """
        salt = gensalt(rounds=self.rounds)
        hashed = hashpw(password.encode("utf-8"), salt)
        return hashed.decode("utf-8")

    def verify_password(self, password: str, password_hash: str) -> bool:
        """Verify password against bcrypt hash.

        Args:
            password: Plain password
            password_hash: Hashed password

        Returns:
            bool: True if password matches
        """
        try:
            return checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
        except Exception:
            return False
