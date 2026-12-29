"""Feedback sheets and the list of results (US-10, US-12, BR-8, BR-10)."""

import csv
import io
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID

from vingrade.grading.access import SessionAccess, group_access, session_access
from vingrade.grading.errors import RuleError
from vingrade.grading.marking import summarise
from vingrade.grading.models import Criterion, Group, ResultState, User
from vingrade.grading.ports import UnitOfWork
from vingrade.grading.results import final_mark
from vingrade.grading.rubrics import format_points
from vingrade.grading.scoring import round_half_up


@dataclass(frozen=True)
class Sheet:
    """What the students of a group may read. It has no field for a grader, on purpose."""

    course: str
    session: str
    group: Group
    scores: Sequence[tuple[Criterion, Decimal]]
    mark: Decimal
    maximum: Decimal
    comment: str

    @property
    def has_rounding_difference(self) -> bool:
        return sum(points for _, points in self.scores) != self.mark


@dataclass(frozen=True)
class SessionResults:
    """All groups in presentation order. Only finalised groups have a sheet."""

    access: SessionAccess
    groups: Sequence[Group]
    maximum: Decimal
    sheets: dict[UUID, Sheet]

    @property
    def not_ready(self) -> list[Group]:
        return [group for group in self.groups if group.id not in self.sheets]


def session_results(uow: UnitOfWork, user: User, session_id: UUID) -> SessionResults:
    access = session_access(uow, user, session_id)
    access.require_instructor()
    criteria = uow.rubrics.criteria(session_id)
    maximum = sum((criterion.max_points for criterion in criteria), Decimal(0))
    marks = uow.marks.submitted_in_session(session_id)
    results = uow.results.finalised_in_session(session_id)
    groups = uow.groups.groups_of(session_id)
    sheets = {}
    for group in groups:
        if result := results.get(group.id):
            final = final_mark(result, criteria, summarise(criteria, marks[group.id]))
            sheets[group.id] = Sheet(
                course=access.course.name,
                session=access.session.name,
                group=group,
                scores=[(one, round_half_up(final.scores[one.id])) for one in criteria],
                mark=round_half_up(final.total),
                maximum=maximum,
                comment=result.final_comment,
            )
    return SessionResults(access, groups, maximum, sheets)


def group_sheet(uow: UnitOfWork, user: User, group_id: UUID) -> Sheet:
    access, group = group_access(uow, user, group_id)
    access.require_instructor()
    result = uow.results.result(group_id)
    if result is None or result.state is not ResultState.FINALISED:
        raise RuleError("This group has no feedback sheet yet, because it is not finalised.")
    return session_results(uow, user, group.session_id).sheets[group_id]


def safe_cell(text: str) -> str:
    """Excel would run a text such as "=1+1" as a formula. An apostrophe makes it plain text."""
    return f"'{text}" if text.startswith(("=", "+", "-", "@")) else text


def to_csv(rows: Iterable[Sequence[str]], separator: str = ",") -> str:
    file = io.StringIO(newline="")
    csv.writer(file, delimiter=separator).writerows(rows)
    return file.getvalue()


def results_csv(results: SessionResults) -> str:
    """One row for each student. Groups that are not finalised have a blank mark."""
    rows = [["Group", "Student", "Student ID", f"Mark (out of {format_points(results.maximum)})"]]
    for group in results.groups:
        sheet = results.sheets.get(group.id)
        mark = format_points(sheet.mark) if sheet else ""
        rows += [
            [safe_cell(group.name), safe_cell(one.name), safe_cell(one.school_id or ""), mark]
            for one in group.students
        ]
    return to_csv(rows)
