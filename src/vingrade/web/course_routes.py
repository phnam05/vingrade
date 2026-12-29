"""The start page."""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

from vingrade.web.deps import CurrentUser, Uow, page

router = APIRouter()


@router.get("/")
def home(request: Request, uow: Uow, user: CurrentUser) -> HTMLResponse:
    return page(request, "home.html", courses=uow.courses.courses_of(user.id))
