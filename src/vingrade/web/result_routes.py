"""Finalising and reopening a group (US-09)."""

from collections.abc import Iterable
from decimal import Decimal
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, Response

from vingrade.grading import feedback, insight, marking, results
from vingrade.grading.errors import AiUnavailableError, RuleError
from vingrade.grading.models import User
from vingrade.grading.ports import UnitOfWork
from vingrade.grading.results import ConfirmationNeededError, FinaliseInput
from vingrade.grading.rubrics import parse_points
from vingrade.grading.scoring import disagreement, mark_total
from vingrade.web.deps import Ai, CurrentUser, Fields, Now, Uow, as_uuid, go, page

router = APIRouter()


def read_final(fields: Iterable[tuple[str, str]]) -> FinaliseInput:
    """Collect the form. An unreadable score is left out, and then reported as missing."""
    given = FinaliseInput()
    own: dict[UUID, Decimal] = {}
    for name, value in fields:
        if name == "comment":
            given.comment = value
        elif name == "reason":
            given.reason = value
        elif name == "seen":
            given.seen = value
        elif name == "confirmed":
            given.confirmed = value == "yes"
        elif name == "asked":
            given.asked_about = {one for text in value.split() if (one := as_uuid(text))}
        elif name == "basis" and value == "own":
            given.own_scores = own
        elif name.startswith("final-") and (points := parse_points(value)) is not None:
            own[as_uuid(name.removeprefix("final-")) or UUID(int=0)] = points
    return given


def show_group(
    request: Request, uow: UnitOfWork, user: User, group_id: UUID, status: int = 200, **more: object
) -> HTMLResponse:
    """The group page, with the result for people who may see the marks."""
    view = marking.view_group(uow, user, group_id)
    values: dict[str, object] = {
        "view": view,
        "finalised": uow.results.is_finalised(group_id),
        "final": results.view_final(uow, view),
        "typed": {},
    }
    if view.summary is not None:
        values["result"] = uow.results.result(group_id)
        totals = [mark_total(mark) for _, mark in view.summary.marks]
        maximum = insight.rubric_maximum(uow, view.access.session.id)
        values["difference"] = disagreement(totals, maximum)
        values["draft"] = feedback.view_draft(uow, view, view.summary)
        values["seen"] = results.version_of(view.summary)
        values["missing"] = results.missing_graders(uow, view.access.session.id, view.summary)
    return page(request, "group.html", status, **(values | more))


@router.get("/groups/{group_id}")
def group_page(request: Request, group_id: UUID, uow: Uow, user: CurrentUser) -> HTMLResponse:
    return show_group(request, uow, user, group_id)


@router.post("/groups/{group_id}/finalise")
def finalise(
    request: Request, group_id: UUID, uow: Uow, user: CurrentUser, now: Now, fields: Fields
) -> Response:
    try:
        results.finalise(uow, user, group_id, read_final(fields), now)
    except RuleError as error:
        uow.rollback()
        # Show the page again with everything that was typed.
        return show_group(
            request,
            uow,
            user,
            group_id,
            400,
            problems=error.problems,
            typed=dict(fields),
            confirm=isinstance(error, ConfirmationNeededError),
        )
    return go(f"/groups/{group_id}#result")


@router.post("/groups/{group_id}/reopen")
def reopen(
    group_id: UUID, uow: Uow, user: CurrentUser, now: Now, reason: Annotated[str, Form()] = ""
) -> Response:
    results.reopen(uow, user, group_id, reason, now)
    return go(f"/groups/{group_id}")


@router.post("/groups/{group_id}/draft")
def request_draft(
    request: Request, group_id: UUID, uow: Uow, user: CurrentUser, now: Now, assistant: Ai
) -> Response:
    try:
        feedback.request_draft(uow, assistant, user, group_id, now)
    except AiUnavailableError:
        problems = ["No draft could be made, because the AI service is not available."]
        problems.append("You can still write the final comment yourself.")
        return show_group(request, uow, user, group_id, 503, problems=problems)
    return go(f"/groups/{group_id}#draft")


@router.post("/groups/{group_id}/draft/{draft_id}/approve")
def approve_draft(
    group_id: UUID, draft_id: UUID, uow: Uow, user: CurrentUser, text: Annotated[str, Form()] = ""
) -> Response:
    feedback.approve_draft(uow, user, group_id, draft_id, text)
    return go(f"/groups/{group_id}#result")
