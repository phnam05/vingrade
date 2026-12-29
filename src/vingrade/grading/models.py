"""The objects of the grading domain. They know nothing about the database or the web."""

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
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


@dataclass(eq=False)
class Level:
    """One possible score for a criterion, such as "2 points: clear and complete"."""

    points: Decimal
    description: str
    id: UUID = field(default_factory=uuid4)


@dataclass(eq=False)
class Criterion:
    """One line of the rubric. A session's criteria together are its rubric."""

    session_id: UUID
    name: str
    max_points: Decimal
    position: int
    levels: list[Level] = field(default_factory=list)
    id: UUID = field(default_factory=uuid4)


@dataclass(eq=False)
class Student:
    """A name on a list. Students have no account.

    `canvas_id` is the number Canvas gives the person, `school_id` the one from the university.
    """

    name: str
    position: int
    canvas_id: str | None = None
    school_id: str | None = None
    id: UUID = field(default_factory=uuid4)


@dataclass(eq=False)
class Group:
    """A presenting group. Its own time limits, if any, replace those of the session."""

    session_id: UUID
    name: str
    position: int
    presentation_seconds: int | None = None
    qa_seconds: int | None = None
    students: list[Student] = field(default_factory=list)
    id: UUID = field(default_factory=uuid4)


class MarkState(StrEnum):
    DRAFT = "draft"
    SUBMITTED = "submitted"


@dataclass(eq=False)
class CriterionScore:
    """`points` is empty while the grader has not chosen a level."""

    criterion_id: UUID
    points: Decimal | None = None
    comment: str = ""
    id: UUID = field(default_factory=uuid4)


@dataclass(eq=False)
class Mark:
    """What one person gives one group."""

    group_id: UUID
    user_id: UUID
    updated_at: datetime
    state: MarkState = MarkState.DRAFT
    overall_comment: str = ""
    submitted_at: datetime | None = None
    scores: list[CriterionScore] = field(default_factory=list)
    id: UUID = field(default_factory=uuid4)


class Action(StrEnum):
    SUBMITTED = "submitted"
    REVISED = "revised"
    FINALISED = "finalised"
    REOPENED = "reopened"


type Values = dict[str, object]


@dataclass(eq=False)
class HistoryEntry:
    """One change of a mark or result. Entries are only ever added (US-11)."""

    group_id: UUID
    user_id: UUID
    action: Action
    created_at: datetime
    old_values: Values | None
    new_values: Values
    reason: str = ""
    id: UUID = field(default_factory=uuid4)


class ResultState(StrEnum):
    GRADING = "grading"
    FINALISED = "finalised"


@dataclass(eq=False)
class FinalScore:
    criterion_id: UUID
    points: Decimal
    id: UUID = field(default_factory=uuid4)


@dataclass(eq=False)
class Result:
    """The official result of a group (BR-6). It never changes what the graders gave.

    `scores` is empty when the instructor accepted the average. The average is then calculated
    from the marks, which cannot change while the group is finalised.
    """

    group_id: UUID
    state: ResultState = ResultState.GRADING
    final_comment: str = ""
    change_reason: str = ""
    scores: list[FinalScore] = field(default_factory=list)
    id: UUID = field(default_factory=uuid4)


class DraftState(StrEnum):
    WAITING = "waiting"
    APPROVED = "approved"


class SentenceKind(StrEnum):
    STRENGTH = "strength"
    IMPROVEMENT = "improvement"


@dataclass(frozen=True)
class Note:
    """A copy of one comment by a grader, without a name or a mark (BR-13).

    The criterion is empty for an overall comment.
    """

    text: str
    criterion_id: UUID | None = None


@dataclass(frozen=True)
class Sentence:
    """`sources` holds places in the draft's list of notes. Only places that exist are kept."""

    text: str
    kind: SentenceKind
    criterion_id: UUID | None = None
    sources: tuple[int, ...] = ()


@dataclass(eq=False)
class FeedbackDraft:
    """What the AI proposed. It becomes a final comment only when an instructor approves it (BR-12).

    The notes are copies, so the sources stay right when a grader edits a comment later.
    """

    group_id: UUID
    created_by: UUID
    created_at: datetime
    notes: list[Note]
    sentences: list[Sentence]
    state: DraftState = DraftState.WAITING
    id: UUID = field(default_factory=uuid4)


@dataclass
class LevelInput:
    """What the instructor typed or the AI suggested, before it is checked."""

    points: str = ""
    description: str = ""


@dataclass
class CriterionInput:
    name: str = ""
    max_points: str = ""
    levels: list[LevelInput] = field(default_factory=list)


@dataclass(frozen=True)
class CodedGroup:
    """A finalised group as the AI sees it: a code, without any names (BR-13)."""

    code: str
    scores: list[tuple[str, str]]  # criterion and points
    comment: str


@dataclass(frozen=True)
class Finding:
    """One strength or weakness that several groups share, with the codes of these groups."""

    text: str
    kind: SentenceKind
    codes: tuple[str, ...] = ()
