"""Settings, read from environment variables."""

import os
from dataclasses import dataclass, field
from typing import Self


@dataclass(frozen=True)
class Settings:
    database_url: str = "postgresql://localhost/vingrade"
    # Browsers send a "secure" cookie only over HTTPS. Turned off for local development.
    secure_cookies: bool = True
    # The address people use, for the links that instructors copy. Empty: use the request's.
    public_url: str = ""
    # Without a key, the app works and says that AI is not available. Never shown in messages.
    gemini_key: str = field(default="", repr=False)
    gemini_model: str = "gemini-3.8-flash"
    # Show pretend drafts that are clearly marked, to try the pages without a key.
    practice_ai: bool = False

    @classmethod
    def from_env(cls) -> Self:
        return cls(
            database_url=os.environ.get("DATABASE_URL", cls.database_url),
            secure_cookies=os.environ.get("VINGRADE_SECURE_COOKIES", "1") != "0",
            gemini_key=os.environ.get("GEMINI_API_KEY", ""),
            gemini_model=os.environ.get("GEMINI_MODEL", cls.gemini_model),
            practice_ai=os.environ.get("VINGRADE_PRACTICE_AI", "0") == "1",
            public_url=os.environ.get("VINGRADE_PUBLIC_URL", "").rstrip("/"),
        )
