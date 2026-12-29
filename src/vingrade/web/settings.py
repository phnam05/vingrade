"""Settings, read from environment variables."""

import os
from dataclasses import dataclass
from typing import Self


@dataclass(frozen=True)
class Settings:
    database_url: str = "postgresql://localhost/vingrade"
    # Browsers send a "secure" cookie only over HTTPS. Turned off for local development.
    secure_cookies: bool = True
    # The address people use, for the links that instructors copy. Empty: use the request's.
    public_url: str = ""

    @classmethod
    def from_env(cls) -> Self:
        return cls(
            database_url=os.environ.get("DATABASE_URL", cls.database_url),
            secure_cookies=os.environ.get("VINGRADE_SECURE_COOKIES", "1") != "0",
            public_url=os.environ.get("VINGRADE_PUBLIC_URL", "").rstrip("/"),
        )
