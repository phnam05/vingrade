"""The one place that decides what a person may do or see (BR-1 and the table in M1 section 3)."""

from dataclasses import dataclass
from uuid import UUID

from vingrade.grading.errors import NotAllowedError, NotFoundError
from vingrade.grading.models import Course, GradingSession, Group, Mark, MarkState, Role, User
from vingrade.grading.ports import UnitOfWork


@dataclass(frozen=True)
class CourseAccess:
    """Proof that a user belongs to a course, and in which role."""

    user: User
    course: Course
    role: Role

    @property
    def is_instructor(self) -> bool:
        return self.role is Role.INSTRUCTOR

    def require_instructor(self) -> None:
        if not self.is_instructor:
            raise NotAllowedError("Only an instructor of this course can do that.")


def course_access(uow: UnitOfWork, user: User, course_id: UUID) -> CourseAccess:
    """Outsiders get "not found", which does not reveal that the course exists."""
    course = uow.courses.course(course_id)
    membership = uow.courses.membership(course_id, user.id)
    if course is None or membership is None:
        raise NotFoundError
    return CourseAccess(user=user, course=course, role=membership.role)


@dataclass(frozen=True)
class SessionAccess(CourseAccess):
    """Proof that a user may open a grading session, and whether they mark in it."""

    session: GradingSession
    is_assigned: bool


def session_access(uow: UnitOfWork, user: User, session_id: UUID) -> SessionAccess:
    """Instructors of the course and the session's current graders may open it (BR-15)."""
    session = uow.courses.session(session_id)
    if session is None:
        raise NotFoundError
    course = course_access(uow, user, session.course_id)
    is_assigned = uow.courses.assignment(session_id, user.id) is not None
    if not course.is_instructor and not is_assigned:
        raise NotFoundError
    return SessionAccess(
        user=user,
        course=course.course,
        role=course.role,
        session=session,
        is_assigned=is_assigned,
    )


def setup_access(uow: UnitOfWork, user: User, session_id: UUID) -> SessionAccess:
    """For changing the setup: instructors only, and one change at a time."""
    uow.courses.lock_session(session_id)
    access = session_access(uow, user, session_id)
    access.require_instructor()
    return access


def may_see_marks(access: SessionAccess, own_mark: Mark | None) -> bool:
    """The rule for independent grading (BR-1). Every page that shows marks must ask this.

    Whoever is assigned to mark, also an instructor, sees nothing before submitting their own
    mark for the group. An instructor who does not mark in this session sees everything.
    """
    return may_see_marks_after(access, own_mark.state if own_mark else None)


def may_see_marks_after(access: SessionAccess, own_state: MarkState | None) -> bool:
    """The same rule, for pages about many groups that only know the state of each own mark."""
    if access.is_assigned:
        return own_state is MarkState.SUBMITTED
    return access.is_instructor


def may_see_final_mark(access: SessionAccess, own_mark: Mark | None) -> bool:
    """Every instructor may see and export final marks (M1 section 3). Graders follow BR-1."""
    return access.is_instructor or may_see_marks(access, own_mark)


def group_access(uow: UnitOfWork, user: User, group_id: UUID) -> tuple[SessionAccess, Group]:
    """For opening a group. The group's own session decides who may."""
    group = uow.groups.group(group_id)
    if group is None:
        raise NotFoundError
    return session_access(uow, user, group.session_id), group
