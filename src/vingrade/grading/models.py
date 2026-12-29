"""The objects of the grading domain. They know nothing about the database or the web."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from uuid import UUID, uuid4


class Role(StrEnum):
    INSTRUCTOR = "instructor"
    GRADER = "grader"


class LinkPurpose(StrEnum):
    ACTIVATE = "activate"
    RESET = "reset"


@dataclass(eq=False)
class User:
    """A person who can sign in. `password_hash` is empty until the account is activated."""

    email: str
    name: str
    can_create_courses: bool = False
    password_hash: str | None = None
    id: UUID = field(default_factory=uuid4)


@dataclass(eq=False)
class AccountLink:
    """A single-use link for setting a password. Only a hash of its secret is kept."""

    user_id: UUID
    purpose: LinkPurpose
    token_hash: str
    expires_at: datetime
    created_at: datetime
    created_by: UUID | None = None  # empty when the team used a command
    used_at: datetime | None = None
    id: UUID = field(default_factory=uuid4)


@dataclass(eq=False)
class SignIn:
    """A signed-in browser. Deleting the row signs that browser out."""

    user_id: UUID
    token_hash: str
    expires_at: datetime
    id: UUID = field(default_factory=uuid4)


@dataclass(eq=False)
class Course:
    name: str
    id: UUID = field(default_factory=uuid4)


@dataclass(eq=False)
class Membership:
    """A person's role in one course. The same person can have another role elsewhere."""

    course_id: UUID
    user_id: UUID
    role: Role
    id: UUID = field(default_factory=uuid4)


@dataclass(eq=False)
class GradingSession:
    """One round of presentations in a course, with its own graders, rubric and groups."""

    course_id: UUID
    name: str
    presentation_seconds: int = 300
    qa_seconds: int = 180
    id: UUID = field(default_factory=uuid4)


@dataclass(eq=False)
class GraderAssignment:
    """Says that a person marks in a session. An instructor marks only if they have one."""

    session_id: UUID
    user_id: UUID
    id: UUID = field(default_factory=uuid4)
