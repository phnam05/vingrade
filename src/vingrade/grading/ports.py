"""What the rules need from the outside world. The `data` layer provides the real versions."""

from collections.abc import Sequence
from datetime import datetime
from types import TracebackType
from typing import Protocol, Self
from uuid import UUID

from vingrade.grading.models import (
    AccountLink,
    CodedGroup,
    Course,
    Criterion,
    CriterionInput,
    FeedbackDraft,
    Finding,
    GraderAssignment,
    GradingSession,
    Group,
    HistoryEntry,
    Mark,
    MarkState,
    Membership,
    Note,
    Result,
    ResultState,
    Sentence,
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

    def lock_course(self, course_id: UUID) -> None:
        """Let only one change to the people of a course happen at a time."""
        ...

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

    def lock(self, group_id: UUID) -> None:
        """Let only one change to this group's marks or result happen at a time."""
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

    def any_for_group(self, group_id: UUID) -> bool:
        """Does the group have any mark, including drafts?"""
        ...

    def own(self, group_id: UUID, user_id: UUID) -> Mark | None: ...

    def submitted(self, group_id: UUID) -> Sequence[tuple[User, Mark]]:
        """Submitted marks with their graders. Ask `may_see_marks` before calling this."""
        ...

    def submitted_in_session(self, session_id: UUID) -> dict[UUID, list[tuple[User, Mark]]]:
        """The same for all groups that have submitted marks, in one step."""
        ...

    def count_submitted(self, group_id: UUID) -> int: ...

    def counts_in_session(self, session_id: UUID) -> dict[UUID, int]:
        """How many marks are submitted, for each group that has any."""
        ...

    def counts_by_grader(self, session_id: UUID) -> dict[UUID, int]:
        """How many marks each person has submitted. People without any are left out."""
        ...

    def own_states(self, session_id: UUID, user_id: UUID) -> dict[UUID, MarkState]:
        """The state of the user's own mark, for each group where they have one."""
        ...


class Results(Protocol):
    def add(self, result: Result) -> None: ...

    def result(self, group_id: UUID) -> Result | None: ...

    def is_finalised(self, group_id: UUID) -> bool: ...

    def finalised_in_session(self, session_id: UUID) -> dict[UUID, Result]:
        """The results of the finalised groups."""
        ...

    def states(self, session_id: UUID) -> dict[UUID, ResultState]:
        """The state of each group that has a result."""
        ...


class History(Protocol):
    """There is no function to change or delete an entry, on purpose (US-11)."""

    def add(self, entry: HistoryEntry) -> None: ...

    def entries(self, group_id: UUID) -> Sequence[HistoryEntry]:
        """Oldest first."""
        ...


class Drafts(Protocol):
    def add(self, draft: FeedbackDraft) -> None: ...

    def waiting(self, group_id: UUID) -> FeedbackDraft | None: ...

    def delete(self, draft: FeedbackDraft) -> None: ...


class Assistant(Protocol):
    """An LLM. It only writes texts (BR-12). Raises AiUnavailableError without a usable answer."""

    def draft_feedback(
        self, criteria: Sequence[Criterion], notes: Sequence[Note]
    ) -> list[Sentence]:
        """Sentences may point to notes that do not exist. The caller must check this."""
        ...

    def summarise_class(self, groups: Sequence[CodedGroup]) -> list[Finding]:
        """Findings may name codes that do not exist. The caller must check this."""
        ...

    def suggest_rubric(self, brief: str) -> list[CriterionInput]:
        """A suggestion that may break the rules for rubrics. Saving checks them."""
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

    @property
    def results(self) -> Results: ...

    @property
    def history(self) -> History: ...

    @property
    def drafts(self) -> Drafts: ...

    def commit(self) -> None: ...

    def rollback(self) -> None: ...

    def __enter__(self) -> Self: ...

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None: ...
