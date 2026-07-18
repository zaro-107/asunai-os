"""JWT token management."""

from datetime import datetime, timedelta
from typing import Optional
from uuid import UUID

from jwt import decode, encode, InvalidTokenError

from asunai_shared import InvalidTokenException, TokenExpiredException
from asunai_auth.interfaces import TokenProvider


class JWTTokenProvider(TokenProvider):
    """JWT token provider."""

    def __init__(
        self,
        secret_key: str,
        algorithm: str = "HS256",
        access_token_expire_minutes: int = 30,
        refresh_token_expire_days: int = 7,
    ):
        """Initialize JWT token provider.

        Args:
            secret_key: Secret key for signing
            algorithm: JWT algorithm
            access_token_expire_minutes: Access token expiration in minutes
            refresh_token_expire_days: Refresh token expiration in days
        """
        self.secret_key = secret_key
        self.algorithm = algorithm
        self.access_token_expire_minutes = access_token_expire_minutes
        self.refresh_token_expire_days = refresh_token_expire_days

    def create_access_token(self, user_id: UUID, data: Optional[dict] = None) -> str:
        """Create access token.

        Args:
            user_id: User ID
            data: Additional token data

        Returns:
            str: Access token
        """
        if data is None:
            data = {}

        to_encode = data.copy()
        to_encode["user_id"] = str(user_id)

        expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        to_encode["exp"] = expire
        to_encode["iat"] = datetime.utcnow()
        to_encode["type"] = "access"

        encoded_jwt = encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt

    def create_refresh_token(self, user_id: UUID) -> str:
        """Create refresh token.

        Args:
            user_id: User ID

        Returns:
            str: Refresh token
        """
        to_encode = {
            "user_id": str(user_id),
            "type": "refresh",
        }

        expire = datetime.utcnow() + timedelta(days=self.refresh_token_expire_days)
        to_encode["exp"] = expire
        to_encode["iat"] = datetime.utcnow()

        encoded_jwt = encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt

    def verify_token(self, token: str) -> dict:
        """Verify and decode token.

        Args:
            token: Token string

        Returns:
            dict: Decoded token data

        Raises:
            InvalidTokenException: If token is invalid
            TokenExpiredException: If token is expired
        """
        try:
            payload = decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except InvalidTokenError as e:
            if "expired" in str(e).lower():
                raise TokenExpiredException()
            raise InvalidTokenException()

    def get_token_user_id(self, token: str) -> UUID:
        """Get user ID from token.

        Args:
            token: Token string

        Returns:
            UUID: User ID

        Raises:
            InvalidTokenException: If token is invalid
        """
        try:
            payload = self.verify_token(token)
            user_id = payload.get("user_id")
            if not user_id:
                raise InvalidTokenException()
            return UUID(user_id)
        except (InvalidTokenException, TokenExpiredException):
            raise InvalidTokenException()
        except Exception:
            raise InvalidTokenException()
