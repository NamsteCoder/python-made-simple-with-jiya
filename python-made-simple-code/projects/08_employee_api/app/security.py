"""Password hashing and login tokens (Chapter 58)."""

import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

import jwt

from . import settings

ALGORITHM = "HS256"
ROLE_RANK = {"viewer": 1, "hr": 2, "admin": 3}


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1)
    return salt.hex() + "$" + digest.hex()


def verify_password(password: str, stored: str) -> bool:
    salt_hex, digest_hex = stored.split("$")
    digest = hashlib.scrypt(
        password.encode("utf-8"), salt=bytes.fromhex(salt_hex), n=2**14, r=8, p=1
    )
    return hmac.compare_digest(digest.hex(), digest_hex)


def create_token(username: str, minutes: int | None = None) -> str:
    minutes = settings.TOKEN_MINUTES if minutes is None else minutes
    expires = datetime.now(timezone.utc) + timedelta(minutes=minutes)
    return jwt.encode({"sub": username, "exp": expires}, settings.SECRET_KEY, algorithm=ALGORITHM)


def verify_token(token: str) -> str | None:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.InvalidTokenError:
        return None
    return payload.get("sub")


def role_allows(role: str, minimum: str) -> bool:
    """Return True if `role` is at least as senior as `minimum`."""
    return ROLE_RANK.get(role, 0) >= ROLE_RANK[minimum]
