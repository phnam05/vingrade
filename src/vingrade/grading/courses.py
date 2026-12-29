"""Courses, grading sessions, graders and time limits (US-02, BR-15)."""

import re
from collections.abc import Sequence
from datetime import datetime
from uuid import UUID

from vingrade.grading.access import course_access, setup_access
from vingrade.grading.accounts import NewLink, clean_email, clean_name, issue_link
from vingrade.grading.errors import NotAllowedError, NotFoundError, RuleError
from vingrade.grading.models import (
    Course,
    GraderAssignment,
    GradingSession,
    Membership,
    Role,
    User,
)
from vingrade.grading.ports import UnitOfWork

LONGEST_LIMIT = 180 * 60


def parse_limit(text: str, what: str, *, shortest: int = 1) -> int:
    """Read minutes ("5") or minutes and seconds ("2:40") as seconds."""
    found = re.fullmatch(r"([0-9]{1,3})(?::([0-5][0-9]))?", text.strip())
    seconds = int(found[1]) * 60 + int(found[2] or 0) if found else -1
    if not shortest <= seconds <= LONGEST_LIMIT:
        raise RuleError(f"Enter the {what} time as minutes, such as 5 or 2:40 (at most 180).")
    return seconds


def format_limit(seconds: int) -> str:
    return f"{seconds // 60}:{seconds % 60:02}"


def create_course(uow: UnitOfWork, actor: User, name: str) -> Course:
    if not actor.can_create_courses:
        raise NotAllowedError("Only instructor accounts can create courses.")
    course = Course(name=clean_name(name, "course name"))
    uow.courses.add_course(course)
    uow.courses.add_membership(Membership(course.id, actor.id, Role.INSTRUCTOR))
    uow.commit()
    return course


def create_session(
    uow: UnitOfWork, actor: User, course_id: UUID, name: str, presentation: str, qa: str
) -> GradingSession:
    course_access(uow, actor, course_id).require_instructor()
    session = GradingSession(
        course_id=course_id,
        name=clean_name(name, "session name"),
        presentation_seconds=parse_limit(presentation, "presentation"),
        qa_seconds=parse_limit(qa, "Q&A", shortest=0),
    )
    uow.courses.add_session(session)
    uow.commit()
    return session


def update_session(
    uow: UnitOfWork, actor: User, session_id: UUID, name: str, presentation: str, qa: str
) -> None:
    session = setup_access(uow, actor, session_id).session
    session.name = clean_name(name, "session name")
    session.presentation_seconds = parse_limit(presentation, "presentation")
    session.qa_seconds = parse_limit(qa, "Q&A", shortest=0)
    uow.commit()


def visible_sessions(uow: UnitOfWork, user: User, course_id: UUID) -> Sequence[GradingSession]:
    """Instructors see every session, graders only the ones they mark in."""
    access = course_access(uow, user, course_id)
    sessions = uow.courses.sessions_of(course_id)
    if access.is_instructor:
        return sessions
    mine = {a.session_id for a in uow.courses.assignments_in(course_id, user.id)}
    return [session for session in sessions if session.id in mine]


def add_grader(
    uow: UnitOfWork, actor: User, session_id: UUID, email: str, name: str, now: datetime
) -> NewLink | None:
    """Add a grader at any time (BR-15). A new person gets an account and an activation link."""
    access = setup_access(uow, actor, session_id)
    uow.courses.lock_course(access.course.id)  # a membership is shared by all sessions
    email = clean_email(email)
    grader = uow.accounts.user_by_email(email)
    link = None
    if grader is None:
        grader = User(email=email, name=clean_name(name, "name for the new grader"))
        uow.accounts.add_user(grader)
        link = issue_link(uow, grader, now, actor)
    if uow.courses.assignment(session_id, grader.id) is not None:
        raise RuleError(f"{grader.name} is already a grader in this session.")
    if uow.courses.membership(access.course.id, grader.id) is None:
        if link is None:
            # Another instructor may still hold a link that would now also open this course.
            uow.accounts.cancel_links(grader.id, now)
        uow.courses.add_membership(Membership(access.course.id, grader.id, Role.GRADER))
    uow.courses.add_assignment(GraderAssignment(session_id, grader.id))
    uow.commit()
    return link


def remove_grader(uow: UnitOfWork, actor: User, session_id: UUID, grader_id: UUID) -> None:
    """Take away access. Marks that were already submitted stay and still count (BR-15)."""
    access = setup_access(uow, actor, session_id)
    uow.courses.lock_course(access.course.id)  # a membership is shared by all sessions
    assignment = uow.courses.assignment(session_id, grader_id)
    membership = uow.courses.membership(access.course.id, grader_id)
    if assignment is None or membership is None:
        raise NotFoundError
    uow.courses.delete_assignment(assignment)
    if membership.role is Role.GRADER and not uow.courses.assignments_in(
        access.course.id, grader_id
    ):
        uow.courses.delete_membership(membership)
    uow.commit()
