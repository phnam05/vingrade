"""Argon2id password hashing (NFR-2)."""

import argon2


class Argon2Hasher:
    def __init__(self) -> None:
        self._hasher = argon2.PasswordHasher()
        self._unused_hash = self._hasher.hash("no account has this password")

    def hash(self, password: str) -> str:
        return self._hasher.hash(password)

    def matches(self, password_hash: str | None, password: str) -> bool:
        try:
            self._hasher.verify(password_hash or self._unused_hash, password)
        except (argon2.exceptions.VerificationError, argon2.exceptions.InvalidHashError):
            return False
        return password_hash is not None
