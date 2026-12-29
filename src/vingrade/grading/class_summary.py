"""Common strengths and weaknesses of a class, written by AI (US-19, BR-12, BR-13)."""

from dataclasses import dataclass, replace
from uuid import UUID

from vingrade.grading.access import SessionAccess, may_see_marks_after, session_access
from vingrade.grading.errors import AiUnavailableError, RuleError
from vingrade.grading.exports import SessionResults, session_results
from vingrade.grading.models import CodedGroup, Finding, Group, SentenceKind, User
from vingrade.grading.ports import Assistant, UnitOfWork
from vingrade.grading.rubrics import format_points

MIN_GROUPS, MAX_FINDINGS, MAX_TEXT = 5, 30, 1_000


@dataclass(frozen=True)
class SharedPoint:
    """A finding with the real groups instead of their codes."""

    text: str
    groups: list[Group]


@dataclass(frozen=True)
class ClassSummary:
    access: SessionAccess
    used: int
    group_count: int
    strengths: list[SharedPoint]
    weaknesses: list[SharedPoint]


def usable_groups(uow: UnitOfWork, results: SessionResults) -> dict[str, Group]:
    """Finalised groups whose marks this person may see (BR-1), each with a code."""
    own = uow.marks.own_states(results.access.session.id, results.access.user.id)
    groups = [
        group
        for group in results.groups
        if group.id in results.sheets and may_see_marks_after(results.access, own.get(group.id))
    ]
    return {f"G{number}": group for number, group in enumerate(groups, start=1)}


def coded(code: str, group: Group, results: SessionResults) -> CodedGroup:
    sheet = results.sheets[group.id]
    scores = [
        (one.name, f"{format_points(points)} of {format_points(one.max_points)}")
        for one, points in sheet.scores
    ]
    return CodedGroup(code, scores, sheet.comment)


def check_findings(findings: list[Finding], groups: dict[str, Group]) -> list[Finding]:
    """Keep only groups that exist, and only findings that are based on one."""
    checked = [
        replace(
            one,
            text=" ".join(one.text.split())[:MAX_TEXT],
            codes=tuple(code for code in groups if code in one.codes),
        )
        for one in findings[:MAX_FINDINGS]
    ]
    checked = [one for one in checked if one.text and one.codes]
    if not checked:
        raise AiUnavailableError("The answer had no usable findings.")
    return checked


def summarise_class(
    uow: UnitOfWork, assistant: Assistant, user: User, session_id: UUID
) -> ClassSummary:
    session_access(uow, user, session_id).require_instructor()
    results = session_results(uow, user, session_id)
    groups = usable_groups(uow, results)
    if len(groups) < MIN_GROUPS:
        raise RuleError(f"At least {MIN_GROUPS} finalised groups are needed. Now: {len(groups)}.")
    sent = [coded(code, group, results) for code, group in groups.items()]
    uow.commit()  # nothing stays locked or connected while the AI is writing
    findings = check_findings(assistant.summarise_class(sent), groups)

    def points(kind: SentenceKind) -> list[SharedPoint]:
        return [
            SharedPoint(one.text, [groups[code] for code in one.codes])
            for one in findings
            if one.kind is kind
        ]

    return ClassSummary(
        access=results.access,
        used=len(groups),
        group_count=len(results.groups),
        strengths=points(SentenceKind.STRENGTH),
        weaknesses=points(SentenceKind.IMPROVEMENT),
    )
