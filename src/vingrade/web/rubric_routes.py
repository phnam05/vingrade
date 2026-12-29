"""The rubric page (US-03)."""

import re
from collections.abc import Iterable
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, Response

from vingrade.grading import rubrics
from vingrade.grading.access import session_access
from vingrade.grading.errors import RuleError
from vingrade.grading.rubrics import CriterionInput, LevelInput
from vingrade.web.deps import CurrentUser, Uow, go, page

router = APIRouter()
CRITERION_FIELD = re.compile(r"c([0-9]{1,4})-(name|max)")
LEVEL_FIELD = re.compile(r"c([0-9]{1,4})-l([0-9]{1,4})-(points|description)")


async def form_fields(request: Request) -> list[tuple[str, str]]:
    """The text fields of a form, in the order of the page."""
    form = await request.form()
    return [(name, value) for name, value in form.multi_items() if isinstance(value, str)]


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


Fields = Annotated[list[tuple[str, str]], Depends(form_fields)]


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


@router.post("/sessions/{session_id}/rubric")
def save_rubric(
    request: Request, session_id: UUID, uow: Uow, user: CurrentUser, fields: Fields
) -> Response:
    given = read_rubric(fields)
    try:
        rubrics.save_rubric(uow, user, session_id, given)
    except RuleError as error:
        # Show what was typed again, so that nothing has to be retyped.
        access = session_access(uow, user, session_id)
        locked = uow.marks.any_in_session(session_id)
        values = {"access": access, "given": given, "locked": locked, "problems": error.problems}
        return page(request, "rubric.html", 400, **values)
    return go(f"/sessions/{session_id}/rubric")
