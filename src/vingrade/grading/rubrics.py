"""Building and locking the rubric (US-03, BR-7)."""

import re
from collections.abc import Sequence
from dataclasses import dataclass, field
from decimal import Decimal
from uuid import UUID

from vingrade.grading.access import setup_access
from vingrade.grading.errors import RuleError
from vingrade.grading.models import Criterion, Level, User
from vingrade.grading.ports import UnitOfWork

MAX_CRITERIA, MAX_LEVELS = 30, 10
LOCKED_PROBLEM = (
    "Grading has started, so criteria, levels and points cannot change. "
    "You can still correct the wording."
)


@dataclass
class LevelInput:
    """What the instructor typed, before it is checked."""

    points: str = ""
    description: str = ""


@dataclass
class CriterionInput:
    name: str = ""
    max_points: str = ""
    levels: list[LevelInput] = field(default_factory=list)


def format_points(points: Decimal) -> str:
    """Show 2.00 as "2" and 1.50 as "1.5"."""
    text = f"{points:f}"
    return text.rstrip("0").rstrip(".") if "." in text else text


def parse_points(text: str) -> Decimal | None:
    """Read 0 to 999.99. A comma is accepted, because many keyboards use one."""
    cleaned = text.strip().replace(",", ".")
    return Decimal(cleaned) if re.fullmatch(r"[0-9]{1,3}(\.[0-9]{1,2})?", cleaned) else None


def as_input(criteria: Sequence[Criterion]) -> list[CriterionInput]:
    """The saved rubric in the form that the instructor edits."""
    return [
        CriterionInput(
            name=criterion.name,
            max_points=format_points(criterion.max_points),
            levels=[LevelInput(format_points(x.points), x.description) for x in criterion.levels],
        )
        for criterion in criteria
    ]


def check_level(where: str, level: LevelInput, maximum: Decimal | None) -> tuple[Level, list[str]]:
    points = parse_points(level.points)
    problems = []
    if points is None:
        problems.append(f"{where}: enter the points as a number, such as 2 or 1.5.")
    elif maximum is not None and points > maximum:
        problems.append(
            f"{where}: {format_points(points)} points is more than "
            f"the maximum of {format_points(maximum)}."
        )
    description = " ".join(level.description.split())
    if not description:
        problems.append(f"{where}: describe the level.")
    elif len(description) > 1000:
        problems.append(f"{where}: the description is too long (1000 characters at most).")
    return Level(points=points or Decimal(0), description=description), problems


def check_criterion(
    session_id: UUID, position: int, given: CriterionInput
) -> tuple[Criterion, list[str]]:
    name = " ".join(given.name.split())
    where = f"Criterion {position}" + (f" ({name[:40]})" if name else "")
    problems = []
    if not name or len(name) > 200:
        problems.append(f"{where}: enter a name of up to 200 characters.")
    maximum = parse_points(given.max_points)
    if not maximum:
        maximum = None
        problems.append(f"{where}: enter the maximum points, more than 0.")
    if not 2 <= len(given.levels) <= MAX_LEVELS:
        problems.append(f"{where}: add 2 to {MAX_LEVELS} levels.")
    levels: list[Level] = []
    for number, text in enumerate(given.levels, start=1):
        level, found = check_level(f"{where}, level {number}", text, maximum)
        if not found and any(level.points == other.points for other in levels):
            found = [f"{where}, level {number}: another level has the same points."]
        levels.append(level)
        problems += found
    levels.sort(key=lambda level: level.points)
    criterion = Criterion(session_id, name, maximum or Decimal(0), position, levels)
    return criterion, problems


def check_rubric(session_id: UUID, given: Sequence[CriterionInput]) -> list[Criterion]:
    """Turn what was typed into a rubric, or list every problem at once."""
    if not 1 <= len(given) <= MAX_CRITERIA:
        raise RuleError(f"Add 1 to {MAX_CRITERIA} criteria.")
    checked = [check_criterion(session_id, n, one) for n, one in enumerate(given, start=1)]
    problems = [problem for _, found in checked for problem in found]
    if problems:
        raise RuleError(*problems)
    return [criterion for criterion, _ in checked]


def structure(criteria: Sequence[Criterion]) -> list[tuple[Decimal, list[Decimal]]]:
    """Everything that decides scores: the order, the maximums and the points."""
    return [(c.max_points, [level.points for level in c.levels]) for c in criteria]


def save_rubric(
    uow: UnitOfWork, actor: User, session_id: UUID, given: Sequence[CriterionInput]
) -> None:
    """Once any mark exists, including a draft, only the wording may change (BR-7)."""
    setup_access(uow, actor, session_id)
    wanted = check_rubric(session_id, given)
    if not uow.marks.any_in_session(session_id):
        uow.rubrics.replace(session_id, wanted)
    else:
        saved = uow.rubrics.criteria(session_id)
        if structure(saved) != structure(wanted):
            raise RuleError(LOCKED_PROBLEM)
        for old, new in zip(saved, wanted, strict=True):
            old.name = new.name
            for old_level, new_level in zip(old.levels, new.levels, strict=True):
                old_level.description = new_level.description
    uow.commit()
