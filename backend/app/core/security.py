"""Password hashing, session tokens and login throttling (standard library only)."""

import hashlib
import hmac
import secrets
import time

_SCRYPT = {"n": 2**14, "r": 8, "p": 1}


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, **_SCRYPT)
    return f"{salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    salt, digest = stored.split("$")
    candidate = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), **_SCRYPT)
    return hmac.compare_digest(candidate.hex(), digest)


def new_session_token() -> str:
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    """Only the hash is stored, so a leaked database does not expose live sessions."""
    return hashlib.sha256(token.encode()).hexdigest()


class LoginThrottle:
    """Block password attempts for a short time after repeated failures."""

    def __init__(self, max_failures: int = 5, lock_seconds: int = 30):
        self.max_failures = max_failures
        self.lock_seconds = lock_seconds
        self.reset()

    def reset(self) -> None:
        self._failures = 0
        self._locked_until = 0.0

    def is_locked(self) -> bool:
        return time.monotonic() < self._locked_until

    def record_failure(self) -> None:
        self._failures += 1
        if self._failures >= self.max_failures:
            self._locked_until = time.monotonic() + self.lock_seconds
            self._failures = 0


login_throttle = LoginThrottle()
