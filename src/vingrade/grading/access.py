"""The one place that decides what a person may do or see (BR-1 and the table in M1 section 3)."""

from dataclasses import dataclass
from uuid import UUID

from vingrade.grading.errors import NotAllowedError, NotFoundError
from vingrade.grading.models import Course, Role, User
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
