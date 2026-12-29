"""Marking a group, and seeing other marks (US-06, US-07, US-08, US-11, US-17)."""

from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
from uuid import UUID

from vingrade.grading.access import SessionAccess, group_access, may_see_marks
from vingrade.grading.errors import NotAllowedError, NotFoundError, RuleError
from vingrade.grading.models import (
    Action,
    Criterion,
    CriterionScore,
    Group,
    HistoryEntry,
    Mark,
    MarkState,
    User,
    Values,
)
from vingrade.grading.ports import UnitOfWork
from vingrade.grading.rubrics import format_points
from vingrade.grading.scoring import average, mark_total

MAX_COMMENT = 5_000


@dataclass
class MarkInput:
    """What a grader sent. `points` holds only the criteria that have a level chosen."""

    points: dict[UUID, Decimal] = field(default_factory=dict)
    comments: dict[UUID, str] = field(default_factory=dict)
    overall_comment: str = ""
    grader_id: UUID | None = None  # whose page this came from


@dataclass(frozen=True)
class MarkSummary:
    """The submitted marks of one group. It exists only for people who may see them."""

    marks: Sequence[tuple[User, Mark]]
    average: Fraction | None
    criterion_averages: dict[UUID, Fraction | None]


@dataclass(frozen=True)
class GroupView:
    access: SessionAccess
    group: Group
    criteria: Sequence[Criterion]
    own_mark: Mark | None
    submitted_count: int
    summary: MarkSummary | None
    previous: Group | None
    next: Group | None

    @property
    def limits(self) -> tuple[int, int]:
        """Presentation and Q&A time. The group's own limits replace the session's (FR-23)."""
        group, session = self.group, self.access.session
        return (
            session.presentation_seconds
            if group.presentation_seconds is None
            else group.presentation_seconds,
            session.qa_seconds if group.qa_seconds is None else group.qa_seconds,
        )


def score_of(mark: Mark, criterion_id: UUID) -> CriterionScore | None:
    for score in mark.scores:
        if score.criterion_id == criterion_id:
            return score
    return None


def summarise(criteria: Sequence[Criterion], marks: Sequence[tuple[User, Mark]]) -> MarkSummary:
    """Averages over submitted marks. The caller has already left out drafts."""
    by_criterion = {
        criterion.id: average(
            [
                score.points
                for _, mark in marks
                if (score := score_of(mark, criterion.id)) and score.points is not None
            ]
        )
        for criterion in criteria
    }
    return MarkSummary(marks, average([mark_total(mark) for _, mark in marks]), by_criterion)


def view_group(uow: UnitOfWork, user: User, group_id: UUID) -> GroupView:
    """Hidden marks are not loaded at all, so they cannot reach the browser (NFR-1)."""
    access, group = group_access(uow, user, group_id)
    own_mark = uow.marks.own(group_id, user.id)
    criteria = uow.rubrics.criteria(access.session.id)
    summary = None
    if may_see_marks(access, own_mark):
        summary = summarise(criteria, uow.marks.submitted(group_id))
    ordered = list(uow.groups.groups_of(access.session.id))
    place = ordered.index(group)
    return GroupView(
        access=access,
        group=group,
        criteria=criteria,
        own_mark=own_mark if access.is_assigned else None,
        submitted_count=uow.marks.count_submitted(group_id),
        summary=summary,
        previous=ordered[place - 1] if place > 0 else None,
        next=ordered[place + 1] if place + 1 < len(ordered) else None,
    )


def check_input(criteria: Sequence[Criterion], given: MarkInput) -> None:
    levels = {criterion.id: {level.points for level in criterion.levels} for criterion in criteria}
    if not levels.keys() >= given.points.keys() | given.comments.keys():
        raise NotFoundError
    for criterion in criteria:
        points = given.points.get(criterion.id)
        if points is not None and points not in levels[criterion.id]:
            raise RuleError(f"{criterion.name}: choose one of the levels.")
    if any(len(text) > MAX_COMMENT for text in [given.overall_comment, *given.comments.values()]):
        raise RuleError(f"A comment is too long ({MAX_COMMENT} characters at most).")


def snapshot(criteria: Sequence[Criterion], mark: Mark) -> Values:
    """The content of a mark for the history, readable even if the rubric's wording changes.

    Points are written in one way ("1", never "1.00"), so that equal marks give equal snapshots.
    """
    scores = []
    for criterion in criteria:
        score = score_of(mark, criterion.id)
        scores.append(
            {
                "criterion": criterion.name,
                "points": format_points(score.points)
                if score and score.points is not None
                else None,
                "comment": score.comment if score else "",
            }
        )
    return {
        "total": format_points(mark_total(mark)),
        "scores": scores,
        "overall_comment": mark.overall_comment,
    }


def fill(criteria: Sequence[Criterion], mark: Mark, given: MarkInput) -> None:
    for criterion in criteria:
        score = score_of(mark, criterion.id)
        if score is None:
            score = CriterionScore(criterion.id)
            mark.scores.append(score)
        score.points = given.points.get(criterion.id)
        score.comment = given.comments.get(criterion.id, "").strip()
    mark.overall_comment = given.overall_comment.strip()


def save_mark(
    uow: UnitOfWork,
    user: User,
    group_id: UUID,
    given: MarkInput,
    now: datetime,
    *,
    submit: bool,
) -> Mark:
    """Save a draft, submit it, or revise a submitted mark.

    A submitted mark never becomes a draft again (BR-3). Every change to it is saved together
    with a history entry, or not at all (NFR-4).
    """
    if given.grader_id not in (None, user.id):
        # On a shared computer, an open page must not be saved under the next person's name.
        raise NotAllowedError(
            "Someone else has signed in on this browser, so this was not saved. "
            "Copy your text, sign in again and reload the page."
        )
    _, group = group_access(uow, user, group_id)
    uow.courses.lock_session(group.session_id, shared=True)
    uow.groups.lock(group_id)
    access, group = group_access(uow, user, group_id)  # look again after waiting
    if not access.is_assigned:
        raise NotAllowedError("You are not a grader in this session.")
    if uow.results.is_finalised(group_id):
        raise RuleError("This group is finalised. Ask the instructor to reopen it.")
    criteria = uow.rubrics.criteria(access.session.id)
    if not criteria:
        raise RuleError("There is no rubric yet. Ask the instructor to add one.")
    check_input(criteria, given)
    missing = [criterion.name for criterion in criteria if criterion.id not in given.points]
    problem = f"Choose a level for: {', '.join(missing)}."

    mark = uow.marks.own(group_id, user.id)
    was_submitted = mark is not None and mark.state is MarkState.SUBMITTED
    if was_submitted and missing:
        raise RuleError(problem)
    if mark is None:
        mark = Mark(group_id, user.id, updated_at=now)
        uow.marks.add(mark)
    old = snapshot(criteria, mark) if was_submitted else None
    fill(criteria, mark, given)
    mark.updated_at = now
    if submit and not missing and not was_submitted:
        mark.state = MarkState.SUBMITTED
        mark.submitted_at = now
    new = snapshot(criteria, mark)
    if mark.state is MarkState.SUBMITTED and new != old:
        action = Action.REVISED if was_submitted else Action.SUBMITTED
        uow.history.add(HistoryEntry(group_id, user.id, action, now, old, new))
    uow.commit()
    if submit and missing:
        # The draft is saved all the same, so nothing that was typed is lost.
        raise RuleError(problem)
    return mark
