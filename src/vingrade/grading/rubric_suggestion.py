"""A rubric suggested by AI from the assignment brief (US-20, BR-12, BR-13)."""

from collections.abc import Sequence
from uuid import UUID

from vingrade.grading.access import session_access
from vingrade.grading.errors import AiUnavailableError, RuleError
from vingrade.grading.models import CriterionInput, LevelInput, User
from vingrade.grading.ports import Assistant, UnitOfWork
from vingrade.grading.rubrics import MAX_CRITERIA, MAX_LEVELS

MAX_BRIEF = 20_000


def shorten(text: str, limit: int) -> str:
    return " ".join(text.split())[:limit]


def tidy(suggested: Sequence[CriterionInput]) -> list[CriterionInput]:
    """Keep the form usable. The real checks run when the instructor saves."""
    return [
        CriterionInput(
            shorten(one.name, 200),
            shorten(one.max_points, 10),
            [
                LevelInput(shorten(level.points, 10), shorten(level.description, 1000))
                for level in one.levels[:MAX_LEVELS]
            ],
        )
        for one in suggested[:MAX_CRITERIA]
    ]


def suggest(
    uow: UnitOfWork, assistant: Assistant, user: User, session_id: UUID, brief: str
) -> list[CriterionInput]:
    """Returns a suggestion and saves nothing, whatever the brief says."""
    access = session_access(uow, user, session_id)
    access.require_instructor()
    if uow.marks.any_in_session(session_id):
        raise RuleError("Grading has started, so the rubric can no longer be replaced.")
    if not brief.strip():
        raise RuleError("Paste the text of the assignment first.")
    if len(brief) > MAX_BRIEF:
        raise RuleError(f"The text is too long ({MAX_BRIEF} characters at most).")
    uow.commit()  # nothing stays locked or connected while the AI is writing
    suggested = tidy(assistant.suggest_rubric(brief))
    if not suggested:
        raise AiUnavailableError("The answer had no criteria.")
    return suggested
