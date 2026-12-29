"""What routes receive: a transaction, the time, and the signed-in user."""

from collections.abc import Iterator
from datetime import UTC, datetime
from fractions import Fraction
from pathlib import Path
from typing import Annotated
from uuid import UUID

from fastapi import Depends, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates

from vingrade.data.database import SqlUnitOfWork
from vingrade.grading import accounts
from vingrade.grading.accounts import NewLink
from vingrade.grading.courses import format_limit
from vingrade.grading.models import User
from vingrade.grading.ports import Assistant, PasswordHasher, UnitOfWork
from vingrade.grading.rubrics import format_points
from vingrade.grading.scoring import mark_total, round_half_up
from vingrade.web.settings import Settings

COOKIE = "vingrade_session"
templates = Jinja2Templates(directory=Path(__file__).parent / "templates")
templates.env.filters["limit"] = format_limit
templates.env.filters["points"] = format_points
templates.env.filters["total"] = mark_total
templates.env.filters["rounded"] = lambda value: format_points(round_half_up(value))


def signed(value: Fraction) -> str:
    """With a plus or minus. The size is rounded, so that +0.125 and -0.125 look alike."""
    size = round_half_up(abs(value))
    return f"{'' if not size else '+' if value > 0 else '−'}{format_points(size)}"


templates.env.filters["signed"] = signed
# The database gives times in the time zone of its own computer.
templates.env.filters["utc"] = lambda moment: moment.astimezone(UTC)


class NotSignedInError(Exception):
    """Nobody is signed in on this browser."""


def get_uow(request: Request) -> Iterator[UnitOfWork]:
    with SqlUnitOfWork(request.app.state.sessions) as uow:
        yield uow


def get_now(request: Request) -> datetime:
    """Tests replace the clock through `app.state.clock`."""
    now: datetime = request.app.state.clock()
    return now


def utc_now() -> datetime:
    return datetime.now(UTC)


def get_settings(request: Request) -> Settings:
    settings: Settings = request.app.state.settings
    return settings


def get_hasher(request: Request) -> PasswordHasher:
    hasher: PasswordHasher = request.app.state.hasher
    return hasher


def get_assistant(request: Request) -> Assistant:
    assistant: Assistant = request.app.state.assistant
    return assistant


Uow = Annotated[UnitOfWork, Depends(get_uow)]
Now = Annotated[datetime, Depends(get_now)]
AppSettings = Annotated[Settings, Depends(get_settings)]
Hasher = Annotated[PasswordHasher, Depends(get_hasher)]
Ai = Annotated[Assistant, Depends(get_assistant)]


def get_user(request: Request, uow: Uow, now: Now) -> User:
    token = request.cookies.get(COOKIE)
    user = accounts.signed_in_user(uow, token, now) if token else None
    if user is None:
        raise NotSignedInError
    request.state.user = user
    return user


CurrentUser = Annotated[User, Depends(get_user)]


def page(request: Request, name: str, status: int = 200, **values: object) -> HTMLResponse:
    """Show a template. Every page can use `user`, which is empty when nobody is signed in."""
    values.setdefault("user", getattr(request.state, "user", None))
    return templates.TemplateResponse(request, name, values, status_code=status)


def go(path: str) -> RedirectResponse:
    """After a change, send the browser to a normal page, so reloading does not repeat it."""
    return RedirectResponse(path, status_code=303)


def show_link(request: Request, settings: Settings, link: NewLink, back: str) -> HTMLResponse:
    """Show a new link once, so that the instructor can copy it."""
    base = settings.public_url or str(request.base_url).rstrip("/")
    address = f"{base}/link/{link.token}"
    return page(request, "new_link.html", link=link, address=address, back=back)


def wants_json(request: Request) -> bool:
    """Our scripts ask for JSON. Links and normal forms get a page."""
    return "application/json" in request.headers.get("accept", "")


def problem(request: Request, status: int, title: str, problems: list[str]) -> Response:
    if wants_json(request):
        return JSONResponse({"problems": problems}, status)
    return page(request, "problem.html", status, title=title, problems=problems)


async def form_fields(request: Request) -> list[tuple[str, str]]:
    """The text fields of a form, in the order of the page."""
    form = await request.form()
    return [(name, value) for name, value in form.multi_items() if isinstance(value, str)]


Fields = Annotated[list[tuple[str, str]], Depends(form_fields)]


def as_uuid(text: str) -> UUID | None:
    try:
        return UUID(text)
    except ValueError:
        return None
