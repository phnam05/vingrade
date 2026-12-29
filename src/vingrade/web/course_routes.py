"""Courses, grading sessions and their graders (US-02)."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, Response

from vingrade.grading import courses, insight
from vingrade.grading.access import course_access, session_access
from vingrade.web.deps import AppSettings, CurrentUser, Now, Uow, go, page, show_link

router = APIRouter()
Text = Annotated[str, Form()]


@router.get("/")
def home(request: Request, uow: Uow, user: CurrentUser) -> HTMLResponse:
    return page(request, "home.html", courses=uow.courses.courses_of(user.id))


@router.post("/courses")
def create_course(uow: Uow, user: CurrentUser, name: Text = "") -> Response:
    return go(f"/courses/{courses.create_course(uow, user, name).id}")


@router.get("/courses/{course_id}")
def course_page(request: Request, course_id: UUID, uow: Uow, user: CurrentUser) -> HTMLResponse:
    access = course_access(uow, user, course_id)
    sessions = courses.visible_sessions(uow, user, course_id)
    return page(request, "course.html", access=access, sessions=sessions)


@router.post("/courses/{course_id}/sessions")
def create_session(
    course_id: UUID,
    uow: Uow,
    user: CurrentUser,
    name: Text = "",
    presentation: Text = "",
    qa: Text = "",
) -> Response:
    session = courses.create_session(uow, user, course_id, name, presentation, qa)
    return go(f"/sessions/{session.id}")


@router.get("/sessions/{session_id}")
def session_page(request: Request, session_id: UUID, uow: Uow, user: CurrentUser) -> HTMLResponse:
    access = session_access(uow, user, session_id)
    graders = uow.courses.graders_of(session_id)
    groups = uow.groups.groups_of(session_id)
    return page(
        request,
        "session.html",
        access=access,
        graders=graders,
        groups=groups,
        states=uow.results.states(session_id),
        # Graders see the sign on the page of a group. Here it would load all marks every time.
        cautions=insight.cautions(uow, access) if access.is_instructor else {},
        counts=uow.marks.counts_in_session(session_id),
        own=uow.marks.own_states(session_id, user.id) if access.is_assigned else {},
    )


@router.post("/sessions/{session_id}")
def update_session(
    session_id: UUID,
    uow: Uow,
    user: CurrentUser,
    name: Text = "",
    presentation: Text = "",
    qa: Text = "",
) -> Response:
    courses.update_session(uow, user, session_id, name, presentation, qa)
    return go(f"/sessions/{session_id}")


@router.post("/sessions/{session_id}/graders")
def add_grader(
    request: Request,
    session_id: UUID,
    uow: Uow,
    user: CurrentUser,
    now: Now,
    settings: AppSettings,
    email: Text = "",
    name: Text = "",
) -> Response:
    link = courses.add_grader(uow, user, session_id, email, name, now)
    back = f"/sessions/{session_id}"
    return show_link(request, settings, link, back) if link else go(back)


@router.post("/sessions/{session_id}/graders/{grader_id}/remove")
def remove_grader(session_id: UUID, grader_id: UUID, uow: Uow, user: CurrentUser) -> Response:
    courses.remove_grader(uow, user, session_id, grader_id)
    return go(f"/sessions/{session_id}")
