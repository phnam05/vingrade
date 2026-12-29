"""Signing in, signing out and single-use links (US-01)."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, Response

from vingrade.grading import accounts
from vingrade.grading.errors import RuleError
from vingrade.web.deps import COOKIE, AppSettings, CurrentUser, Hasher, Now, Uow, go, page

router = APIRouter()


@router.get("/sign-in")
def sign_in_page(request: Request) -> HTMLResponse:
    return page(request, "sign_in.html")


@router.post("/sign-in")
def sign_in(
    request: Request,
    uow: Uow,
    hasher: Hasher,
    now: Now,
    settings: AppSettings,
    email: Annotated[str, Form()] = "",
    password: Annotated[str, Form()] = "",
) -> Response:
    try:
        token = accounts.sign_in(uow, hasher, email, password, now)
    except RuleError as error:
        return page(request, "sign_in.html", 400, problems=error.problems, email=email)
    response = go("/")
    response.set_cookie(
        COOKIE,
        token,
        max_age=int(accounts.SIGN_IN_LASTS.total_seconds()),
        httponly=True,
        secure=settings.secure_cookies,
        samesite="lax",
    )
    return response


@router.post("/sign-out")
def sign_out(request: Request, uow: Uow) -> Response:
    token = request.cookies.get(COOKIE)
    if token:
        accounts.sign_out(uow, token)
    response = go("/sign-in")
    response.delete_cookie(COOKIE)
    return response


@router.get("/link/{token}")
def link_page(request: Request, token: str, uow: Uow, now: Now) -> HTMLResponse:
    try:
        accounts.usable_link(uow, token, now)
    except RuleError as error:
        return page(request, "problem.html", 410, title="Link not valid", problems=error.problems)
    return page(request, "set_password.html", token=token, minimum=accounts.MIN_PASSWORD)


@router.post("/link/{token}")
def use_link(
    request: Request,
    token: str,
    uow: Uow,
    hasher: Hasher,
    now: Now,
    password: Annotated[str, Form()] = "",
    repeated: Annotated[str, Form()] = "",
) -> Response:
    try:
        if password != repeated:
            raise RuleError("The two passwords are not the same.")
        user = accounts.set_password(uow, hasher, token, password, now)
    except RuleError as error:
        return page(
            request,
            "set_password.html",
            400,
            token=token,
            minimum=accounts.MIN_PASSWORD,
            problems=error.problems,
        )
    return page(request, "sign_in.html", email=user.email, notice="Password saved. Sign in now.")


@router.post("/courses/{course_id}/graders/{grader_id}/link")
def make_link(
    request: Request,
    course_id: UUID,
    grader_id: UUID,
    uow: Uow,
    user: CurrentUser,
    now: Now,
    settings: AppSettings,
) -> HTMLResponse:
    link = accounts.link_for_grader(uow, user, course_id, grader_id, now)
    base = settings.public_url or str(request.base_url).rstrip("/")
    return page(request, "new_link.html", link=link, address=f"{base}/link/{link.token}", back="/")
