"""History, progress and grader comparison (US-14, US-15, US-16)."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query, Request
from fastapi.responses import HTMLResponse

from vingrade.grading import insight
from vingrade.web.deps import CurrentUser, Uow, page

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
