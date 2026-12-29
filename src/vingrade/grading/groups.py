"""Creating and correcting groups (US-04, US-05)."""

from collections.abc import Sequence
from uuid import UUID

from vingrade.grading.access import SessionAccess, setup_access
from vingrade.grading.accounts import clean_name
from vingrade.grading.courses import parse_limit
from vingrade.grading.errors import NotFoundError, RuleError
from vingrade.grading.group_import import read_groups
from vingrade.grading.models import Group, Student, User
from vingrade.grading.ports import UnitOfWork


def import_groups(uow: UnitOfWork, actor: User, session_id: UUID, text: str) -> None:
    """Save a checked file. Everything is checked again, because the browser sent it back."""
    setup_access(uow, actor, session_id)
    if uow.marks.any_in_session(session_id):
        raise RuleError("Grading has started, so a new file cannot replace the groups.")
    file = read_groups(text)
    if file.problems:
        raise RuleError(*file.problems)
    uow.groups.replace(
        session_id,
        [
            Group(session_id, group.name, position, students=group.students)
            for position, group in enumerate(file.groups, start=1)
        ],
    )
    uow.commit()


def group_setup(uow: UnitOfWork, actor: User, group_id: UUID) -> tuple[SessionAccess, Group]:
    """The group, for an instructor who wants to change it."""
    group = uow.groups.group(group_id)
    if group is None:
        raise NotFoundError
    access = setup_access(uow, actor, group.session_id)
    # Someone may have changed the group while we waited for our turn.
    group = uow.groups.group(group_id)
    if group is None:
        raise NotFoundError
    return access, group


def require_no_marks(uow: UnitOfWork, *groups: Group) -> None:
    """Members share one mark (BR-8), so a marked group must keep its members."""
    problems = []
    for group in groups:
        names = [grader.name for grader, _ in uow.marks.submitted(group.id)]
        if names:
            problems.append(f"{group.name} already has marks from {', '.join(names)}.")
        elif uow.marks.any_for_group(group.id):
            # Drafts are private (BR-2), so the message does not say whose it is.
            problems.append(f"A grader has already started to mark {group.name}.")
    if problems:
        raise RuleError(*problems)


def other_group(uow: UnitOfWork, group: Group, other_id: UUID) -> Group:
    """A second group, which must belong to the same session."""
    other = uow.groups.group(other_id)
    if other is None or other.session_id != group.session_id:
        raise NotFoundError
    if other is group:
        raise RuleError("Choose another group.")
    return other


def find_student(group: Group, student_id: UUID) -> Student:
    for student in group.students:
        if student.id == student_id:
            return student
    raise NotFoundError


def number(students: Sequence[Student]) -> None:
    for position, student in enumerate(students, start=1):
        student.position = position


def update_group(
    uow: UnitOfWork, actor: User, group_id: UUID, name: str, presentation: str, qa: str
) -> None:
    """Change the name and the group's own time limits. An empty limit means the session's."""
    _, group = group_setup(uow, actor, group_id)
    group.name = clean_name(name, "group name")
    group.presentation_seconds = (
        parse_limit(presentation, "presentation") if presentation.strip() else None
    )
    group.qa_seconds = parse_limit(qa, "Q&A", shortest=0) if qa.strip() else None
    uow.commit()


def move_group(uow: UnitOfWork, actor: User, group_id: UUID, position: int) -> Group:
    """Give the group another place in the presentation order. Marks do not change."""
    access, group = group_setup(uow, actor, group_id)
    others = [g for g in uow.groups.groups_of(access.session.id) if g is not group]
    place = min(max(position, 1), len(others) + 1)
    others.insert(place - 1, group)
    for new_position, one in enumerate(others, start=1):
        one.position = new_position
    uow.commit()
    return group


def merge_groups(uow: UnitOfWork, actor: User, group_id: UUID, into_id: UUID) -> Group:
    access, group = group_setup(uow, actor, group_id)
    target = other_group(uow, group, into_id)
    require_no_marks(uow, group, target)
    for student in list(group.students):
        group.students.remove(student)
        target.students.append(student)
    number(target.students)
    uow.groups.delete(group)
    remaining = [g for g in uow.groups.groups_of(access.session.id) if g is not group]
    for position, one in enumerate(remaining, start=1):
        one.position = position
    uow.commit()
    return target


def add_student(uow: UnitOfWork, actor: User, group_id: UUID, name: str, school_id: str) -> None:
    """Add a late student. They get the same mark as the rest of the group (BR-8)."""
    _, group = group_setup(uow, actor, group_id)
    if uow.results.is_finalised(group_id):
        raise RuleError(f"{group.name} is finalised. Reopen it before adding a student.")
    name, school_id = clean_name(name, "student's name"), " ".join(school_id.split())
    if len(school_id) > 100:
        raise RuleError("The student ID is too long.")
    for other in uow.groups.groups_of(group.session_id):
        for student in other.students:
            same_id = school_id and student.school_id == school_id
            same_name = student.name.casefold() == name.casefold()
            both_have_ids = school_id and student.school_id
            if same_id or (same_name and not both_have_ids):
                raise RuleError(f"{student.name} is already in {other.name}.")
    group.students.append(Student(name, len(group.students) + 1, school_id=school_id or None))
    uow.commit()


def move_student(
    uow: UnitOfWork, actor: User, group_id: UUID, student_id: UUID, into_id: UUID
) -> None:
    _, group = group_setup(uow, actor, group_id)
    student = find_student(group, student_id)
    target = other_group(uow, group, into_id)
    require_no_marks(uow, group, target)
    group.students.remove(student)
    target.students.append(student)
    number(group.students)
    number(target.students)
    uow.commit()


def remove_student(uow: UnitOfWork, actor: User, group_id: UUID, student_id: UUID) -> None:
    _, group = group_setup(uow, actor, group_id)
    student = find_student(group, student_id)
    require_no_marks(uow, group)
    group.students.remove(student)
    number(group.students)
    uow.commit()
