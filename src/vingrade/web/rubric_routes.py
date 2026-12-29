"""The rubric page (US-03)."""

import re
from collections.abc import Iterable, Sequence
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, Response

from vingrade.grading import rubric_suggestion, rubrics
from vingrade.grading.access import session_access
from vingrade.grading.errors import AiUnavailableError, RuleError
from vingrade.grading.models import CriterionInput, LevelInput, User
from vingrade.grading.ports import UnitOfWork
from vingrade.web.deps import Ai, CurrentUser, Fields, Uow, go, page

router = APIRouter()
CRITERION_FIELD = re.compile(r"c([0-9]{1,4})-(name|max)")
LEVEL_FIELD = re.compile(r"c([0-9]{1,4})-l([0-9]{1,4})-(points|description)")


def read_rubric(fields: Iterable[tuple[str, str]]) -> list[CriterionInput]:
    """Collect fields such as `c0-name` and `c0-l1-points`. The numbers only group fields."""
    criteria: dict[str, CriterionInput] = {}
    levels: dict[tuple[str, str], LevelInput] = {}
    for name, value in fields:
        if found := CRITERION_FIELD.fullmatch(name):
            criterion = criteria.setdefault(found[1], CriterionInput())
            setattr(criterion, "name" if found[2] == "name" else "max_points", value)
        elif found := LEVEL_FIELD.fullmatch(name):
            key = (found[1], found[2])
            if key not in levels:
                levels[key] = LevelInput()
                criteria.setdefault(found[1], CriterionInput()).levels.append(levels[key])
            setattr(levels[key], found[3], value)
    return list(criteria.values())


@router.get("/sessions/{session_id}/rubric")
def rubric_page(request: Request, session_id: UUID, uow: Uow, user: CurrentUser) -> HTMLResponse:
    access = session_access(uow, user, session_id)
    criteria = uow.rubrics.criteria(session_id)
    return page(
        request,
        "rubric.html",
        access=access,
        criteria=criteria,
        given=rubrics.as_input(criteria) or [CriterionInput(levels=[LevelInput(), LevelInput()])],
        locked=uow.marks.any_in_session(session_id),
    )


def show_input(
    request: Request,
    uow: UnitOfWork,
    user: User,
    session_id: UUID,
    given: Sequence[CriterionInput],
    status: int = 200,
    **more: object,
) -> HTMLResponse:
    """The form with a rubric that is not saved."""
    access = session_access(uow, user, session_id)
    locked = uow.marks.any_in_session(session_id)
    values: dict[str, object] = {"access": access, "given": given, "locked": locked}
    return page(request, "rubric.html", status, **(values | more))


@router.post("/sessions/{session_id}/rubric")
def save_rubric(
    request: Request, session_id: UUID, uow: Uow, user: CurrentUser, fields: Fields
) -> Response:
    given = read_rubric(fields)
    try:
        rubrics.save_rubric(uow, user, session_id, given)
    except RuleError as error:
        # Show what was typed again, so that nothing has to be retyped.
        return show_input(request, uow, user, session_id, given, 400, problems=error.problems)
    return go(f"/sessions/{session_id}/rubric")


@router.post("/sessions/{session_id}/rubric/suggestion")
def suggest_rubric(
    request: Request,
    session_id: UUID,
    uow: Uow,
    user: CurrentUser,
    assistant: Ai,
    brief: Annotated[str, Form()] = "",
) -> HTMLResponse:
    """Fill the form with a suggestion. Nothing is saved before the instructor saves it."""
    try:
        given = rubric_suggestion.suggest(uow, assistant, user, session_id, brief)
    except (AiUnavailableError, RuleError) as error:
        problems = ["No rubric could be suggested, because the AI service is not available."]
        if isinstance(error, RuleError):
            problems = error.problems
        saved = rubrics.as_input(uow.rubrics.criteria(session_id))
        status = 400 if isinstance(error, RuleError) else 503
        return show_input(
            request, uow, user, session_id, saved, status, problems=problems, brief=brief
        )
    notice = "This is a suggestion by AI. Nothing is saved yet: change what you like, then save."
    return show_input(request, uow, user, session_id, given, notice=notice, brief=brief)
