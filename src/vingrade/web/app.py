"""The FastAPI application. This is where the three layers are connected."""

from collections.abc import Awaitable, Callable
from pathlib import Path
from urllib.parse import urlsplit

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException

from vingrade.data.database import make_engine, make_sessions
from vingrade.data.gemini import GeminiAssistant
from vingrade.data.passwords import Argon2Hasher
from vingrade.data.stand_ins import NoAssistant, PracticeAssistant
from vingrade.grading.errors import NotAllowedError, NotFoundError, RuleError
from vingrade.grading.ports import Assistant
from vingrade.web import (
    account_routes,
    course_routes,
    export_routes,
    group_routes,
    insight_routes,
    marking_routes,
    result_routes,
    rubric_routes,
)
from vingrade.web.deps import NotSignedInError, go, problem, utc_now
from vingrade.web.settings import Settings

SECURITY_HEADERS = {
    "Content-Security-Policy": (
        "default-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'"
    ),
    "Referrer-Policy": "same-origin",
    "X-Content-Type-Options": "nosniff",
}
NOT_FOUND = "This page does not exist, or you do not have access to it."


def same_site(request: Request) -> bool:
    """Was this change sent by one of our own pages? Browsers always say where it came from."""
    origin = request.headers.get("origin")
    return origin is not None and urlsplit(origin).netloc == request.headers.get("host")


async def protect(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    """Refuse changes sent by other websites, and add security headers to every answer."""
    if request.method not in ("GET", "HEAD", "OPTIONS") and not same_site(request):
        response: Response = problem(request, 403, "Refused", ["Open VinGrade and try again."])
    else:
        response = await call_next(request)
    response.headers.update(SECURITY_HEADERS)
    if not request.url.path.startswith("/static/"):
        # Marks must not stay readable through the Back button after signing out.
        response.headers["Cache-Control"] = "no-store"
    return response


def show_not_signed_in(request: Request, error: Exception) -> Response:
    if request.method == "GET":
        return go("/sign-in")
    problems = ["You are not signed in any more. Sign in and try again."]
    return problem(request, 401, "Not signed in", problems)


def show_not_found(request: Request, error: Exception) -> Response:
    return problem(request, 404, "Not found", [NOT_FOUND])


def show_not_allowed(request: Request, error: Exception) -> Response:
    return problem(request, 403, "Not allowed", [str(error)])


def show_rule(request: Request, error: Exception) -> Response:
    problems = error.problems if isinstance(error, RuleError) else [str(error)]
    return problem(request, 400, "That did not work", problems)


def show_http_error(request: Request, error: Exception) -> Response:
    status = error.status_code if isinstance(error, HTTPException) else 500
    if status == 404:
        return show_not_found(request, error)
    return problem(request, status, "Problem", ["Please try again."])


def make_assistant(settings: Settings) -> Assistant:
    if settings.gemini_key:
        return GeminiAssistant(settings.gemini_key, settings.gemini_model)
    return PracticeAssistant() if settings.practice_ai else NoAssistant()


def create_app(settings: Settings) -> FastAPI:
    app = FastAPI(title="VinGrade", docs_url=None, redoc_url=None, openapi_url=None)
    app.state.settings = settings
    app.state.engine = make_engine(settings.database_url)
    app.state.sessions = make_sessions(app.state.engine)
    app.state.hasher = Argon2Hasher()
    app.state.clock = utc_now
    app.state.assistant = make_assistant(settings)

    app.middleware("http")(protect)
    app.add_exception_handler(NotSignedInError, show_not_signed_in)
    app.add_exception_handler(NotFoundError, show_not_found)
    app.add_exception_handler(NotAllowedError, show_not_allowed)
    app.add_exception_handler(RuleError, show_rule)
    app.add_exception_handler(HTTPException, show_http_error)
    # A malformed ID in an address is the same as an address that does not exist.
    app.add_exception_handler(RequestValidationError, show_not_found)

    app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"))
    app.include_router(account_routes.router)
    app.include_router(course_routes.router)
    app.include_router(rubric_routes.router)
    app.include_router(group_routes.router)
    app.include_router(marking_routes.router)
    app.include_router(result_routes.router)
    app.include_router(export_routes.router)
    app.include_router(insight_routes.router)

    @app.get("/health")
    def health() -> dict[str, str]:
        """Report that the app is running."""
        return {"status": "ok"}

    return app


app = create_app(Settings.from_env())
