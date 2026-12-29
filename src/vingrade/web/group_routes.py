"""Importing and correcting groups (US-04, US-05)."""

from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Form, Request, UploadFile
from fastapi.responses import HTMLResponse, Response

from vingrade.grading import group_import, groups
from vingrade.grading.access import session_access
from vingrade.grading.group_import import GroupFile
from vingrade.web.deps import CurrentUser, Uow, go, page

router = APIRouter()
Text = Annotated[str, Form()]


@router.get("/sessions/{session_id}/groups")
def groups_page(request: Request, session_id: UUID, uow: Uow, user: CurrentUser) -> HTMLResponse:
    access = session_access(uow, user, session_id)
    access.require_instructor()
    return page(
        request,
        "groups.html",
        access=access,
        groups=uow.groups.groups_of(session_id),
        locked=uow.marks.any_in_session(session_id),
    )


@router.post("/sessions/{session_id}/groups/preview")
def preview(
    request: Request, session_id: UUID, uow: Uow, user: CurrentUser, file: UploadFile
) -> HTMLResponse:
    """Show what would be imported. Nothing is saved."""
    access = session_access(uow, user, session_id)
    access.require_instructor()
    data, text = file.file.read(group_import.MAX_BYTES + 1), ""
    if len(data) > group_import.MAX_BYTES:
        found = GroupFile(problems=["The file is too large (500 KB at most)."])
    else:
        try:
            text = group_import.decode(data)
            found = group_import.read_groups(text)
        except ValueError:
            found = GroupFile(problems=[group_import.ENCODING_PROBLEM])
    return page(
        request,
        "group_preview.html",
        400 if found.problems else 200,
        access=access,
        file=found,
        text=text,
        problems=found.problems,
        replaces=len(uow.groups.groups_of(session_id)),
    )


@router.post("/sessions/{session_id}/groups/import")
def confirm_import(session_id: UUID, uow: Uow, user: CurrentUser, text: Text = "") -> Response:
    groups.import_groups(uow, user, session_id, text)
    return go(f"/sessions/{session_id}/groups")


@router.get("/groups/{group_id}/edit")
def edit_page(request: Request, group_id: UUID, uow: Uow, user: CurrentUser) -> HTMLResponse:
    access, group = groups.group_setup(uow, user, group_id)
    others = [g for g in uow.groups.groups_of(access.session.id) if g is not group]
    marked = uow.marks.any_for_group(group_id)
    values: dict[str, Any] = {"access": access, "group": group, "others": others, "marked": marked}
    return page(request, "group_edit.html", **values, finalised=uow.results.is_finalised(group_id))


@router.post("/groups/{group_id}/edit")
def update_group(
    group_id: UUID,
    uow: Uow,
    user: CurrentUser,
    name: Text = "",
    presentation: Text = "",
    qa: Text = "",
) -> Response:
    groups.update_group(uow, user, group_id, name, presentation, qa)
    return go(f"/groups/{group_id}/edit")


@router.post("/groups/{group_id}/position")
def move_group(
    group_id: UUID, uow: Uow, user: CurrentUser, position: Annotated[int, Form()]
) -> Response:
    group = groups.move_group(uow, user, group_id, position)
    return go(f"/sessions/{group.session_id}/groups#g{group.id}")


@router.post("/groups/{group_id}/merge")
def merge(group_id: UUID, uow: Uow, user: CurrentUser, into: Annotated[UUID, Form()]) -> Response:
    target = groups.merge_groups(uow, user, group_id, into)
    return go(f"/groups/{target.id}/edit")


@router.post("/groups/{group_id}/students")
def add_student(
    group_id: UUID, uow: Uow, user: CurrentUser, name: Text = "", school_id: Text = ""
) -> Response:
    groups.add_student(uow, user, group_id, name, school_id)
    return go(f"/groups/{group_id}/edit")


@router.post("/groups/{group_id}/students/{student_id}/move")
def move_student(
    group_id: UUID,
    student_id: UUID,
    uow: Uow,
    user: CurrentUser,
    into: Annotated[UUID, Form()],
) -> Response:
    groups.move_student(uow, user, group_id, student_id, into)
    return go(f"/groups/{group_id}/edit")


@router.post("/groups/{group_id}/students/{student_id}/remove")
def remove_student(group_id: UUID, student_id: UUID, uow: Uow, user: CurrentUser) -> Response:
    groups.remove_student(uow, user, group_id, student_id)
    return go(f"/groups/{group_id}/edit")
