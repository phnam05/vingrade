"""Pages that help an instructor look again: caution signs, history, progress and comparison.

US-13 to US-16, BR-5 and BR-11. Nothing here changes a mark.
"""

from collections.abc import Collection, Sequence
from dataclasses import dataclass, field
from decimal import Decimal
from fractions import Fraction
from uuid import UUID

from vingrade.grading.access import (
    SessionAccess,
    group_access,
    may_see_marks,
    may_see_marks_after,
    session_access,
)
from vingrade.grading.models import Group, HistoryEntry, Mark, User, Values
from vingrade.grading.ports import UnitOfWork
from vingrade.grading.scoring import average, disagreement, mark_total

MIN_GROUPS, BANDS = 5, 5


def visible_marks(uow: UnitOfWork, access: SessionAccess) -> dict[UUID, list[tuple[User, Mark]]]:
    """Submitted marks of the groups for which this person may see them (BR-1)."""
    own = uow.marks.own_states(access.session.id, access.user.id)
    return {
        group_id: marks
        for group_id, marks in uow.marks.submitted_in_session(access.session.id).items()
        if may_see_marks_after(access, own.get(group_id))
    }


def rubric_maximum(uow: UnitOfWork, session_id: UUID) -> Decimal:
    return sum((one.max_points for one in uow.rubrics.criteria(session_id)), Decimal(0))


def cautions(uow: UnitOfWork, access: SessionAccess) -> dict[UUID, Decimal]:
    """The groups with a large disagreement, as far as this person may know about it."""
    maximum = rubric_maximum(uow, access.session.id)
    found = {
        group_id: disagreement([mark_total(mark) for _, mark in marks], maximum)
        for group_id, marks in visible_marks(uow, access).items()
    }
    return {group_id: difference for group_id, difference in found.items() if difference}


# --- History (US-14) ---


@dataclass(frozen=True)
class Change:
    """One line of a history entry. `old` is empty when there was nothing before."""

    what: str
    old: str
    new: str


@dataclass(frozen=True)
class HistoryLine:
    entry: HistoryEntry
    person: str
    reason: str
    changes: list[Change]


@dataclass(frozen=True)
class HistoryView:
    access: SessionAccess
    group: Group
    lines: list[HistoryLine]
    marks_hidden: bool


def readable(values: Values | None) -> dict[str, str]:
    """The saved values as a flat list of names and texts."""
    names = {
        "state": "State",
        "total": "Total",
        "basis": "Based on",
        "overall_comment": "Overall comment",
        "final_comment": "Final comment",
    }
    found = {names[key]: str(value) for key, value in (values or {}).items() if key in names}
    scores = (values or {}).get("scores")
    for score in scores if isinstance(scores, list) else []:
        found[f"{score['criterion']}: points"] = str(score["points"])
        found[f"{score['criterion']}: comment"] = str(score.get("comment", ""))
    return found


def changes(entry: HistoryEntry) -> list[Change]:
    old, new = readable(entry.old_values), readable(entry.new_values)
    return [
        Change(what, old.get(what, ""), new.get(what, ""))
        for what in {**new, **old}
        if old.get(what, "") != new.get(what, "")
    ]


def view_history(uow: UnitOfWork, user: User, group_id: UUID) -> HistoryView:
    """Before submitting their own mark, a grading instructor sees who and when, but no values."""
    access, group = group_access(uow, user, group_id)
    access.require_instructor()
    visible = may_see_marks(access, uow.marks.own(group_id, user.id))
    people: dict[UUID, str] = {}
    lines = []
    for entry in uow.history.entries(group_id):
        if entry.user_id not in people:
            person = uow.accounts.user(entry.user_id)
            people[entry.user_id] = person.name if person else ""
        lines.append(
            HistoryLine(
                entry,
                people[entry.user_id],
                entry.reason if visible else "",
                changes(entry) if visible else [],
            )
        )
    return HistoryView(access, group, lines, not visible)


# --- Progress (US-15) ---


@dataclass(frozen=True)
class Progress:
    access: SessionAccess
    group_count: int
    graders: list[tuple[User, int]]


def view_progress(uow: UnitOfWork, user: User, session_id: UUID) -> Progress:
    access = session_access(uow, user, session_id)
    access.require_instructor()
    counts = uow.marks.counts_by_grader(session_id)
    graders = [(one, counts.get(one.id, 0)) for one in uow.courses.graders_of(session_id)]
    return Progress(access, len(uow.groups.groups_of(session_id)), graders)


# --- Comparison (US-16) ---


@dataclass(frozen=True)
class Pattern:
    """How one grader marked the compared groups."""

    grader: User
    average: Fraction
    lowest: Decimal
    highest: Decimal
    spread: Decimal  # standard deviation
    distribution: list[int]  # how many totals are in each band
    from_panel: Fraction  # positive: more generous than the panel


@dataclass(frozen=True)
class Comparison:
    access: SessionAccess
    graders: list[User]  # everyone who can be chosen
    chosen: set[UUID]
    group_count: int
    bands: list[tuple[Decimal, Decimal]]
    patterns: list[Pattern] = field(default_factory=list)  # empty when there is too little


def standard_deviation(totals: Sequence[Decimal]) -> Decimal:
    middle = average(totals) or Fraction(0)
    variance = sum(((Fraction(one) - middle) ** 2 for one in totals), Fraction(0)) / len(totals)
    return (Decimal(variance.numerator) / Decimal(variance.denominator)).sqrt()


def distribution(totals: Sequence[Decimal], maximum: Decimal) -> list[int]:
    """How many totals are in each fifth of the scale. The limit belongs to the higher band."""
    counts = [0] * BANDS
    for one in totals:
        counts[min(int(Fraction(one) * BANDS / Fraction(maximum)), BANDS - 1)] += 1
    return counts


def compare_graders(
    uow: UnitOfWork, user: User, session_id: UUID, only: Collection[UUID] = ()
) -> Comparison:
    """Use only the groups that every compared grader has marked (BR-11).

    `only` leaves out graders, for example one who has just started.
    """
    access = session_access(uow, user, session_id)
    access.require_instructor()
    totals = {
        group_id: {grader.id: mark_total(mark) for grader, mark in marks}
        for group_id, marks in visible_marks(uow, access).items()
    }
    active = {grader_id for group in totals.values() for grader_id in group}
    graders = [one for one in uow.courses.graders_of(session_id) if one.id in active]
    chosen = [one for one in graders if not only or one.id in only]
    shared = [group for group in totals.values() if all(one.id in group for one in chosen)]
    maximum = rubric_maximum(uow, session_id)
    comparison = Comparison(
        access=access,
        graders=graders,
        chosen={one.id for one in chosen},
        group_count=len(shared),
        bands=[(maximum * n / BANDS, maximum * (n + 1) / BANDS) for n in range(BANDS)],
    )
    if len(chosen) < 2 or len(shared) < MIN_GROUPS:
        return comparison
    panel = average([group[one.id] for group in shared for one in chosen]) or Fraction(0)
    for grader in chosen:
        own = [group[grader.id] for group in shared]
        mean = average(own) or Fraction(0)
        comparison.patterns.append(
            Pattern(
                grader=grader,
                average=mean,
                lowest=min(own),
                highest=max(own),
                spread=standard_deviation(own),
                distribution=distribution(own, maximum),
                # The same as the average of the differences for each group.
                from_panel=mean - panel,
            )
        )
    return comparison
