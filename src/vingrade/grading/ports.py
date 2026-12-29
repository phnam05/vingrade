"""What the rules need from the outside world. The `data` layer provides the real versions."""

from collections.abc import Sequence
from datetime import datetime
from types import TracebackType
from typing import Protocol, Self
from uuid import UUID

from vingrade.grading.models import (
    AccountLink,
    Course,
    Criterion,
    GraderAssignment,
    GradingSession,
    Group,
    Mark,
    Membership,
    SignIn,
    User,
)


class PasswordHasher(Protocol):
    def hash(self, password: str) -> str: ...

    def matches(self, password_hash: str | None, password: str) -> bool:
        """Take the same time whether or not there is a hash, so accounts cannot be guessed."""
        ...


class Accounts(Protocol):
    def add_user(self, user: User) -> None: ...

    def user(self, user_id: UUID) -> User | None: ...

    def user_by_email(self, email: str) -> User | None: ...

    def replace_link(self, link: AccountLink) -> None:
        """Save a link and end the user's older ones. They are kept as a record."""
        ...

    def cancel_links(self, user_id: UUID, now: datetime) -> None:
        """End the user's unused links."""
        ...

    def link(self, token_hash: str) -> AccountLink | None:
        """Read the link again from the database, even if it was loaded before."""
        ...

    def links_of(self, user_id: UUID) -> Sequence[AccountLink]: ...

    def lock_email(self, email: str) -> None:
        """Let only one sign-in, new link or new password for this address run at a time."""
        ...

    def latest_failures(self, email: str, limit: int) -> Sequence[datetime]:
        """The newest failed sign-ins, newest first."""
        ...

    def add_failure(self, email: str, at: datetime) -> None: ...

    def clear_failures(self, email: str) -> None: ...

    def add_sign_in(self, sign_in: SignIn) -> None: ...

    def sign_in(self, token_hash: str) -> SignIn | None: ...

    def delete_sign_in(self, token_hash: str) -> None: ...

    def delete_sign_ins_of(self, user_id: UUID) -> None: ...


class Courses(Protocol):
    def add_course(self, course: Course) -> None: ...

    def course(self, course_id: UUID) -> Course | None: ...

    def courses_of(self, user_id: UUID) -> Sequence[tuple[Course, Membership]]: ...

    def add_membership(self, membership: Membership) -> None: ...

    def membership(self, course_id: UUID, user_id: UUID) -> Membership | None: ...

    def memberships_of(self, user_id: UUID) -> Sequence[Membership]: ...

    def delete_membership(self, membership: Membership) -> None: ...

    def add_session(self, session: GradingSession) -> None: ...

    def session(self, session_id: UUID) -> GradingSession | None: ...

    def lock_session(self, session_id: UUID, *, shared: bool = False) -> None:
        """Make other transactions wait. Many can hold a shared lock, only one a full lock.

        Saving marks takes a shared lock. Changing the rubric, groups or graders takes a full
        one, so the setup cannot change in the middle of saving a mark.
        """
        ...

    def sessions_of(self, course_id: UUID) -> Sequence[GradingSession]: ...

    def assignments_in(self, course_id: UUID, user_id: UUID) -> Sequence[GraderAssignment]: ...

    def assignment(self, session_id: UUID, user_id: UUID) -> GraderAssignment | None: ...

    def add_assignment(self, assignment: GraderAssignment) -> None: ...

    def delete_assignment(self, assignment: GraderAssignment) -> None: ...

    def graders_of(self, session_id: UUID) -> Sequence[User]: ...


class Rubrics(Protocol):
    def criteria(self, session_id: UUID) -> Sequence[Criterion]:
        """The rubric in order, with the levels from low to high."""
        ...

    def replace(self, session_id: UUID, criteria: Sequence[Criterion]) -> None: ...


class Groups(Protocol):
    def add(self, group: Group) -> None: ...

    def group(self, group_id: UUID) -> Group | None:
        """Read the group again from the database, even if it was loaded before."""
        ...

    def groups_of(self, session_id: UUID) -> Sequence[Group]:
        """In presentation order."""
        ...

    def replace(self, session_id: UUID, groups: Sequence[Group]) -> None: ...

    def delete(self, group: Group) -> None: ...


class Marks(Protocol):
    def add(self, mark: Mark) -> None: ...

    def any_in_session(self, session_id: UUID) -> bool:
        """Does any mark exist, including drafts?"""
        ...

    def graders_with_marks(self, group_id: UUID) -> Sequence[User]:
        """Who has a mark for this group, including drafts. Not what is in it."""
        ...


class UnitOfWork(Protocol):
    """One database transaction. Everything is saved by `commit`, or nothing is."""

    @property
    def accounts(self) -> Accounts: ...

    @property
    def courses(self) -> Courses: ...

    @property
    def rubrics(self) -> Rubrics: ...

    @property
    def groups(self) -> Groups: ...

    @property
    def marks(self) -> Marks: ...

    def commit(self) -> None: ...

    def __enter__(self) -> Self: ...

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None: ...
