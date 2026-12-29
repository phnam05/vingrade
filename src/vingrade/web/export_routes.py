"""Feedback sheets, the list of results, and the file for Canvas (US-10, US-12)."""

import io
import re
import zipfile
from pathlib import Path
from typing import Annotated
from urllib.parse import quote
from uuid import UUID

from fastapi import APIRouter, Form, Request, UploadFile
from fastapi.responses import HTMLResponse, Response

from vingrade.grading import canvas_export, exports
from vingrade.grading.errors import RuleError
from vingrade.grading.exports import Sheet
from vingrade.grading.group_import import ENCODING_PROBLEM, decode
from vingrade.web.deps import CurrentUser, Uow, page, templates

router = APIRouter()
STYLE = (Path(__file__).parent / "static" / "sheet.css").read_text("utf-8")
BYTE_ORDER_MARK = "\ufeff"  # tells Excel that the file is UTF-8


def file_name(text: str) -> str:
    """Letters of any language, digits, spaces and hyphens. Windows refuses some other signs."""
    return " ".join(re.sub(r"[^\w -]", " ", text).split())[:100] or "file"


def download(content: str | bytes, name: str, kind: str) -> Response:
    headers = {"Content-Disposition": f"attachment; filename*=UTF-8''{quote(name)}"}
    return Response(content, media_type=kind, headers=headers)


def sheet_page(sheet: Sheet) -> str:
    """A page in one file, so that it can be sent to students and printed."""
    return templates.get_template("sheet.html").render(sheet=sheet, style=STYLE)


@router.get("/groups/{group_id}/sheet")
def one_sheet(group_id: UUID, uow: Uow, user: CurrentUser) -> Response:
    sheet = exports.group_sheet(uow, user, group_id)
    name = f"{file_name(sheet.group.name)} feedback.html"
    return download(sheet_page(sheet), name, "text/html")


@router.get("/sessions/{session_id}/sheets")
def all_sheets(session_id: UUID, uow: Uow, user: CurrentUser) -> Response:
    results = exports.session_results(uow, user, session_id)
    if not results.sheets:
        raise RuleError("No group is finalised yet.")
    file = io.BytesIO()
    with zipfile.ZipFile(file, "w", zipfile.ZIP_DEFLATED) as archive:
        for sheet in results.sheets.values():
            # The position keeps the names different and in order.
            name = f"{sheet.group.position:03} {file_name(sheet.group.name)}.html"
            archive.writestr(name, sheet_page(sheet))
        if results.not_ready:
            names = "\n".join(group.name for group in results.not_ready)
            archive.writestr("Not ready.txt", f"These groups are not finalised yet:\n{names}\n")
    name = f"{file_name(results.access.session.name)} feedback sheets.zip"
    return download(file.getvalue(), name, "application/zip")


@router.get("/sessions/{session_id}/results")
def results_page(request: Request, session_id: UUID, uow: Uow, user: CurrentUser) -> HTMLResponse:
    results = exports.session_results(uow, user, session_id)
    return page(request, "results.html", results=results, access=results.access)


@router.get("/sessions/{session_id}/results.csv")
def results_file(session_id: UUID, uow: Uow, user: CurrentUser) -> Response:
    results = exports.session_results(uow, user, session_id)
    name = f"{file_name(results.access.session.name)} results.csv"
    return download(BYTE_ORDER_MARK + exports.results_csv(results), name, "text/csv")


@router.post("/sessions/{session_id}/canvas")
def check_gradebook(
    request: Request, session_id: UUID, uow: Uow, user: CurrentUser, file: UploadFile
) -> HTMLResponse:
    """Show who gets a mark. The file is not stored: the page carries it to the next step."""
    results = exports.session_results(uow, user, session_id)
    data = file.file.read(canvas_export.MAX_GRADEBOOK_BYTES + 1)
    if len(data) > canvas_export.MAX_GRADEBOOK_BYTES:
        raise RuleError("The file is too large (2 MB at most).")
    try:
        text = decode(data)
    except ValueError as error:
        raise RuleError(ENCODING_PROBLEM) from error
    gradebook = canvas_export.read_gradebook(text)
    points = {
        one: canvas_export.different_maximum(gradebook, one, results.maximum)
        for one in gradebook.assignments
    }
    return page(
        request,
        "canvas.html",
        results=results,
        access=results.access,
        plan=canvas_export.plan_export(gradebook, results),
        points=points,
        text=text,
    )


@router.post("/sessions/{session_id}/canvas/file")
def canvas_file(
    session_id: UUID,
    uow: Uow,
    user: CurrentUser,
    text: Annotated[str, Form()] = "",
    assignment: Annotated[str, Form()] = "",
) -> Response:
    results = exports.session_results(uow, user, session_id)
    plan = canvas_export.plan_export(canvas_export.read_gradebook(text), results)
    name = f"{file_name(results.access.session.name)} for Canvas.csv"
    return download(canvas_export.canvas_csv(plan, assignment), name, "text/csv")
