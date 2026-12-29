"""The marking page (US-06, US-07, US-08, US-17)."""

import re
from collections.abc import Iterable
from uuid import UUID

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, JSONResponse, Response

from vingrade.grading import marking
from vingrade.grading.errors import RuleError
from vingrade.grading.marking import MarkInput
from vingrade.grading.rubrics import format_points, parse_points
from vingrade.grading.scoring import mark_total
from vingrade.web.deps import CurrentUser, Fields, Now, Uow, go, page, wants_json

router = APIRouter()
FIELD = re.compile(r"(points|comment)-([0-9a-f-]{36})")


def as_uuid(text: str) -> UUID | None:
    try:
        return UUID(text)
    except ValueError:
        return None


def read_mark(fields: Iterable[tuple[str, str]]) -> MarkInput:
    """Collect fields such as `points-<criterion>` and `comment-<criterion>`."""
    given = MarkInput()
    for name, value in fields:
        value = value.replace("\r\n", "\n")
        found = FIELD.fullmatch(name)
        if name == "overall":
            given.overall_comment = value
        elif name == "grader":
            given.grader_id = as_uuid(value) or UUID(int=0)
        elif found:
            criterion_id = as_uuid(found[2])
            if criterion_id is None:
                continue
            if found[1] == "comment":
                given.comments[criterion_id] = value
            elif (points := parse_points(value)) is not None:
                given.points[criterion_id] = points
            else:
                raise RuleError("Choose one of the levels.")
    return given


@router.get("/groups/{group_id}")
def group_page(request: Request, group_id: UUID, uow: Uow, user: CurrentUser) -> HTMLResponse:
    return page(request, "group.html", view=marking.view_group(uow, user, group_id))


@router.post("/groups/{group_id}/mark")
def save_mark(
    request: Request, group_id: UUID, uow: Uow, user: CurrentUser, now: Now, fields: Fields
) -> Response:
    """The page saves by itself after each change. Only the button sends `submit`."""
    submit = any(name == "submit" for name, _ in fields)
    mark = marking.save_mark(uow, user, group_id, read_mark(fields), now, submit=submit)
    if wants_json(request):
        return JSONResponse({"state": mark.state, "total": format_points(mark_total(mark))})
    return go(f"/groups/{group_id}")
