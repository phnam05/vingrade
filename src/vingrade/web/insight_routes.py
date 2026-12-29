"""History, progress, comparison and class summary (US-14, US-15, US-16, US-19)."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query, Request
from fastapi.responses import HTMLResponse, Response

from vingrade.grading import class_summary, insight
from vingrade.grading.errors import AiUnavailableError
from vingrade.web.deps import Ai, CurrentUser, Uow, page, problem

router = APIRouter()


@router.get("/groups/{group_id}/history")
def history(request: Request, group_id: UUID, uow: Uow, user: CurrentUser) -> HTMLResponse:
    view = insight.view_history(uow, user, group_id)
    return page(request, "history.html", view=view, access=view.access)


@router.get("/sessions/{session_id}/progress")
def progress(request: Request, session_id: UUID, uow: Uow, user: CurrentUser) -> HTMLResponse:
    view = insight.view_progress(uow, user, session_id)
    return page(request, "progress.html", view=view, access=view.access)


@router.get("/sessions/{session_id}/comparison")
def comparison(
    request: Request,
    session_id: UUID,
    uow: Uow,
    user: CurrentUser,
    grader: Annotated[list[UUID] | None, Query()] = None,
) -> HTMLResponse:
    view = insight.compare_graders(uow, user, session_id, grader or [])
    return page(
        request, "comparison.html", view=view, access=view.access, minimum=insight.MIN_GROUPS
    )


@router.post("/sessions/{session_id}/summary")
def summary(
    request: Request, session_id: UUID, uow: Uow, user: CurrentUser, assistant: Ai
) -> Response:
    """The summary is shown once and not stored."""
    try:
        view = class_summary.summarise_class(uow, assistant, user, session_id)
    except AiUnavailableError:
        text = "The AI service is not available. Nothing has changed."
        return problem(request, 503, "No summary could be made", [text])
    return page(request, "summary.html", view=view, access=view.access)
