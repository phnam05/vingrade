"""Finalising and reopening a group (US-09, BR-6, BR-9)."""

from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
from uuid import UUID

from vingrade.grading.access import SessionAccess, group_access, may_see_final_mark, may_see_marks
from vingrade.grading.errors import NotAllowedError, NotFoundError, RuleError
from vingrade.grading.marking import GroupView, MarkSummary, summarise
from vingrade.grading.models import (
    Action,
    Criterion,
    FinalScore,
    Group,
    HistoryEntry,
    Result,
    ResultState,
    User,
    Values,
)
from vingrade.grading.ports import UnitOfWork
from vingrade.grading.rubrics import format_points
from vingrade.grading.scoring import round_half_up

MAX_FINAL_COMMENT, MAX_REASON = 10_000, 1_000


class ConfirmationNeededError(RuleError):
    """Some graders have not submitted. The instructor may continue or cancel (BR-9)."""

    def __init__(self, names: Sequence[str]) -> None:
        super().__init__(f"Not submitted yet: {', '.join(names)}.")


@dataclass
class FinaliseInput:
    """`own_scores` is None when the instructor accepts the average."""

    comment: str = ""
    own_scores: dict[UUID, Decimal] | None = None
    reason: str = ""
    confirmed: bool = False
    asked_about: set[UUID] | None = None  # the missing graders that the warning named
    seen: str | None = None  # the marks that were on the instructor's page


@dataclass(frozen=True)
class FinalMark:
    """Exact scores. They are rounded only when they are shown."""

    scores: dict[UUID, Fraction] = field(default_factory=dict)

    @property
    def total(self) -> Fraction:
        return sum(self.scores.values(), Fraction(0))


@dataclass(frozen=True)
class FinalResult:
    """The official result of a finalised group."""

    mark: FinalMark
    comment: str
    change_reason: str


def view_final(uow: UnitOfWork, view: GroupView) -> FinalResult | None:
    result = uow.results.result(view.group.id)
    if result is None or result.state is not ResultState.FINALISED:
        return None
    if not may_see_final_mark(view.access, view.own_mark):
        return None
    summary = summarise(view.criteria, uow.marks.submitted(view.group.id))
    mark = final_mark(result, view.criteria, summary)
    return FinalResult(mark, result.final_comment, result.change_reason)


def version_of(summary: MarkSummary) -> str:
    """Changes whenever a submitted mark is added or edited."""
    return "|".join(f"{mark.id}@{mark.updated_at.isoformat()}" for _, mark in summary.marks)


def final_mark(result: Result, criteria: Sequence[Criterion], summary: MarkSummary) -> FinalMark:
    own = {score.criterion_id: Fraction(score.points) for score in result.scores}
    averages = {key: value or Fraction(0) for key, value in summary.criterion_averages.items()}
    return FinalMark({criterion.id: (own or averages)[criterion.id] for criterion in criteria})


def missing_graders(uow: UnitOfWork, session_id: UUID, summary: MarkSummary) -> list[User]:
    submitted = {grader.id for grader, _ in summary.marks}
    return [user for user in uow.courses.graders_of(session_id) if user.id not in submitted]


def instructor_access(uow: UnitOfWork, user: User, group_id: UUID) -> tuple[SessionAccess, Group]:
    """For changing a result: instructors only, and one change to the group at a time."""
    _, group = group_access(uow, user, group_id)
    uow.courses.lock_session(group.session_id, shared=True)
    uow.groups.lock(group_id)
    access, group = group_access(uow, user, group_id)
    access.require_instructor()
    return access, group


def clean_comment(text: str) -> str:
    comment = text.replace("\r\n", "\n").strip()
    if not comment:
        raise RuleError("Write a final comment first.")
    if len(comment) > MAX_FINAL_COMMENT:
        raise RuleError(f"The final comment is too long ({MAX_FINAL_COMMENT} characters at most).")
    return comment


def clean_reason(text: str, problem: str) -> str:
    reason = " ".join(text.split())
    if not reason:
        raise RuleError(problem)
    if len(reason) > MAX_REASON:
        raise RuleError(f"The reason is too long ({MAX_REASON} characters at most).")
    return reason


def check_own_scores(criteria: Sequence[Criterion], own: dict[UUID, Decimal]) -> None:
    if not own.keys() <= {criterion.id for criterion in criteria}:
        raise NotFoundError
    problems = [
        f"{criterion.name}: enter 0 to {format_points(criterion.max_points)} points."
        for criterion in criteria
        if criterion.id not in own or own[criterion.id] > criterion.max_points
    ]
    if problems:
        raise RuleError(*problems)


def replace_scores(result: Result, points: dict[UUID, Decimal]) -> None:
    """Reuses the rows from an earlier time, because each criterion may have only one."""
    old = {score.criterion_id: score for score in result.scores}
    new = [old.get(key) or FinalScore(key, value) for key, value in points.items()]
    for score in new:
        score.points = points[score.criterion_id]
    result.scores[:] = new


def snapshot(result: Result, criteria: Sequence[Criterion], mark: FinalMark) -> Values:
    return {
        "state": result.state.value,
        "total": format_points(round_half_up(mark.total)),
        "basis": "own scores" if result.scores else "average",
        "scores": [
            {
                "criterion": criterion.name,
                "points": format_points(round_half_up(mark.scores[criterion.id])),
            }
            for criterion in criteria
        ],
        "final_comment": result.final_comment,
    }


def finalise(
    uow: UnitOfWork, user: User, group_id: UUID, given: FinaliseInput, now: datetime
) -> None:
    access, _ = instructor_access(uow, user, group_id)
    if not may_see_marks(access, uow.marks.own(group_id, user.id)):
        raise NotAllowedError("Submit your own mark for this group first.")
    result = uow.results.result(group_id)
    if result is None:
        result = Result(group_id)
        uow.results.add(result)
    if result.state is ResultState.FINALISED:
        raise RuleError("This group is already finalised.")
    criteria = uow.rubrics.criteria(access.session.id)
    summary = summarise(criteria, uow.marks.submitted(group_id))
    if not summary.marks:
        raise RuleError("At least one mark must be submitted first.")
    if given.seen is not None and given.seen != version_of(summary):
        raise RuleError("The marks changed while this page was open. Look at them again first.")

    if not given.comment.strip() and uow.drafts.waiting(group_id):
        raise RuleError("Approve the feedback draft, or write your own comment.")
    result.final_comment = clean_comment(given.comment)
    changed: dict[UUID, Decimal] = {}
    result.change_reason = ""
    if given.own_scores is not None:
        check_own_scores(criteria, given.own_scores)
        if any(
            Fraction(given.own_scores[key]) != average
            for key, average in summary.criterion_averages.items()
        ):
            result.change_reason = clean_reason(
                given.reason, "Give a reason for a mark that differs from the average."
            )
            changed = given.own_scores
    replace_scores(result, changed)
    missing = missing_graders(uow, access.session.id, summary)
    is_new = given.asked_about is not None and any(
        grader.id not in given.asked_about for grader in missing
    )
    if missing and (is_new or not given.confirmed):
        raise ConfirmationNeededError([grader.name for grader in missing])

    result.state = ResultState.FINALISED
    values = snapshot(result, criteria, final_mark(result, criteria, summary))
    uow.history.add(
        HistoryEntry(
            group_id, user.id, Action.FINALISED, now, None, values, reason=result.change_reason
        )
    )
    uow.commit()


def reopen(uow: UnitOfWork, user: User, group_id: UUID, reason: str, now: datetime) -> None:
    """Back to Grading. The comment stays, as a starting point for the next time."""
    access, _ = instructor_access(uow, user, group_id)
    result = uow.results.result(group_id)
    if result is None or result.state is not ResultState.FINALISED:
        raise RuleError("This group is not finalised.")
    reason = clean_reason(reason, "Give a reason for reopening this group.")
    criteria = uow.rubrics.criteria(access.session.id)
    summary = summarise(criteria, uow.marks.submitted(group_id))
    old = snapshot(result, criteria, final_mark(result, criteria, summary))
    result.state = ResultState.GRADING
    uow.history.add(
        HistoryEntry(
            group_id,
            user.id,
            Action.REOPENED,
            now,
            old,
            {"state": result.state.value},
            reason=reason,
        )
    )
    uow.commit()
