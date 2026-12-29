"""Loading and saving objects. Nothing here decides who may do something."""

from collections.abc import Sequence
from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import delete, func, insert, select, update
from sqlalchemy.orm import Session

from vingrade.data import tables as t
from vingrade.grading.models import (
    AccountLink,
    Course,
    Criterion,
    DraftState,
    FeedbackDraft,
    GraderAssignment,
    GradingSession,
    Group,
    HistoryEntry,
    Mark,
    MarkState,
    Membership,
    Result,
    ResultState,
    SignIn,
    User,
)


class SqlAccounts:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add_user(self, user: User) -> None:
        self._session.add(user)
        self._session.flush()

    def user(self, user_id: UUID) -> User | None:
        return self._session.get(User, user_id)

    def user_by_email(self, email: str) -> User | None:
        return self._session.scalar(select(User).where(t.users.c.email == email))

    def replace_link(self, link: AccountLink) -> None:
        self.cancel_links(link.user_id, link.created_at)
        self._session.add(link)

    def cancel_links(self, user_id: UUID, now: datetime) -> None:
        links = t.account_links
        self._session.execute(
            update(links)
            .where(links.c.user_id == user_id, links.c.used_at.is_(None), links.c.expires_at > now)
            .values(expires_at=now)
        )

    def links_of(self, user_id: UUID) -> Sequence[AccountLink]:
        return self._session.scalars(
            select(AccountLink).where(t.account_links.c.user_id == user_id)
        ).all()

    def link(self, token_hash: str) -> AccountLink | None:
        return self._session.scalar(
            select(AccountLink)
            .where(t.account_links.c.token_hash == token_hash)
            .execution_options(populate_existing=True)
        )

    def lock_email(self, email: str) -> None:
        # PostgreSQL releases this lock by itself when the transaction ends.
        self._session.execute(select(func.pg_advisory_xact_lock(func.hashtext(email))))

    def latest_failures(self, email: str, limit: int) -> Sequence[datetime]:
        failures = t.sign_in_failures
        return self._session.scalars(
            select(failures.c.failed_at)
            .where(failures.c.email == email)
            .order_by(failures.c.failed_at.desc())
            .limit(limit)
        ).all()

    def add_failure(self, email: str, at: datetime) -> None:
        self._session.execute(
            insert(t.sign_in_failures).values(id=uuid4(), email=email, failed_at=at)
        )

    def clear_failures(self, email: str) -> None:
        self._session.execute(delete(t.sign_in_failures).where(t.sign_in_failures.c.email == email))

    def add_sign_in(self, sign_in: SignIn) -> None:
        self._session.add(sign_in)

    def sign_in(self, token_hash: str) -> SignIn | None:
        return self._session.scalar(select(SignIn).where(t.sign_ins.c.token_hash == token_hash))

    def delete_sign_in(self, token_hash: str) -> None:
        self._session.execute(delete(t.sign_ins).where(t.sign_ins.c.token_hash == token_hash))

    def delete_sign_ins_of(self, user_id: UUID) -> None:
        self._session.execute(delete(t.sign_ins).where(t.sign_ins.c.user_id == user_id))


class SqlCourses:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add_course(self, course: Course) -> None:
        self._session.add(course)
        self._session.flush()

    def course(self, course_id: UUID) -> Course | None:
        return self._session.get(Course, course_id)

    def lock_course(self, course_id: UUID) -> None:
        self._session.execute(
            select(t.courses.c.id).where(t.courses.c.id == course_id).with_for_update()
        )

    def courses_of(self, user_id: UUID) -> Sequence[tuple[Course, Membership]]:
        rows = self._session.execute(
            select(Course, Membership)
            .join(t.memberships, t.memberships.c.course_id == t.courses.c.id)
            .where(t.memberships.c.user_id == user_id)
            .order_by(t.courses.c.name)
        )
        return [(course, membership) for course, membership in rows]

    def add_membership(self, membership: Membership) -> None:
        self._session.add(membership)
        self._session.flush()

    def membership(self, course_id: UUID, user_id: UUID) -> Membership | None:
        return self._session.scalar(
            select(Membership).where(
                t.memberships.c.course_id == course_id, t.memberships.c.user_id == user_id
            )
        )

    def memberships_of(self, user_id: UUID) -> Sequence[Membership]:
        return self._session.scalars(
            select(Membership).where(t.memberships.c.user_id == user_id)
        ).all()

    def delete_membership(self, membership: Membership) -> None:
        self._session.delete(membership)

    def add_session(self, session: GradingSession) -> None:
        self._session.add(session)
        self._session.flush()

    def session(self, session_id: UUID) -> GradingSession | None:
        return self._session.get(GradingSession, session_id)

    def lock_session(self, session_id: UUID, *, shared: bool = False) -> None:
        self._session.scalar(
            select(GradingSession)
            .where(t.sessions.c.id == session_id)
            .with_for_update(read=shared)
            .execution_options(populate_existing=True)
        )

    def sessions_of(self, course_id: UUID) -> Sequence[GradingSession]:
        return self._session.scalars(
            select(GradingSession)
            .where(t.sessions.c.course_id == course_id)
            .order_by(t.sessions.c.name)
        ).all()

    def assignments_in(self, course_id: UUID, user_id: UUID) -> Sequence[GraderAssignment]:
        return self._session.scalars(
            select(GraderAssignment)
            .join(t.sessions, t.sessions.c.id == t.grader_assignments.c.session_id)
            .where(t.sessions.c.course_id == course_id, t.grader_assignments.c.user_id == user_id)
        ).all()

    def assignment(self, session_id: UUID, user_id: UUID) -> GraderAssignment | None:
        table = t.grader_assignments
        return self._session.scalar(
            select(GraderAssignment).where(
                table.c.session_id == session_id, table.c.user_id == user_id
            )
        )

    def add_assignment(self, assignment: GraderAssignment) -> None:
        self._session.add(assignment)

    def delete_assignment(self, assignment: GraderAssignment) -> None:
        self._session.delete(assignment)

    def graders_of(self, session_id: UUID) -> Sequence[User]:
        return self._session.scalars(
            select(User)
            .join(t.grader_assignments, t.grader_assignments.c.user_id == t.users.c.id)
            .where(t.grader_assignments.c.session_id == session_id)
            .order_by(t.users.c.name, t.users.c.email)
        ).all()


class SqlRubrics:
    def __init__(self, session: Session) -> None:
        self._session = session

    def criteria(self, session_id: UUID) -> Sequence[Criterion]:
        return self._session.scalars(
            select(Criterion)
            .where(t.criteria.c.session_id == session_id)
            .order_by(t.criteria.c.position)
        ).all()

    def replace(self, session_id: UUID, criteria: Sequence[Criterion]) -> None:
        for old in self.criteria(session_id):
            self._session.delete(old)
        self._session.flush()
        self._session.add_all(criteria)


class SqlGroups:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, group: Group) -> None:
        self._session.add(group)

    def group(self, group_id: UUID) -> Group | None:
        return self._session.scalar(
            select(Group).where(t.groups.c.id == group_id).execution_options(populate_existing=True)
        )

    def lock(self, group_id: UUID) -> None:
        self._session.execute(
            select(t.groups.c.id).where(t.groups.c.id == group_id).with_for_update()
        )

    def groups_of(self, session_id: UUID) -> Sequence[Group]:
        return self._session.scalars(
            select(Group).where(t.groups.c.session_id == session_id).order_by(t.groups.c.position)
        ).all()

    def replace(self, session_id: UUID, groups: Sequence[Group]) -> None:
        for old in self.groups_of(session_id):
            self._session.delete(old)
        self._session.flush()
        self._session.add_all(groups)

    def delete(self, group: Group) -> None:
        self._session.delete(group)


class SqlMarks:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, mark: Mark) -> None:
        self._session.add(mark)

    def any_in_session(self, session_id: UUID) -> bool:
        found = self._session.scalar(
            select(t.marks.c.id)
            .join(t.groups, t.groups.c.id == t.marks.c.group_id)
            .where(t.groups.c.session_id == session_id)
            .limit(1)
        )
        return found is not None

    def any_for_group(self, group_id: UUID) -> bool:
        marks = t.marks
        found = select(marks.c.id).where(marks.c.group_id == group_id).limit(1)
        return self._session.scalar(found) is not None

    def own(self, group_id: UUID, user_id: UUID) -> Mark | None:
        return self._session.scalar(
            select(Mark)
            .where(t.marks.c.group_id == group_id, t.marks.c.user_id == user_id)
            .execution_options(populate_existing=True)
        )

    def submitted(self, group_id: UUID) -> Sequence[tuple[User, Mark]]:
        rows = self._session.execute(
            select(User, Mark)
            .join(t.marks, t.marks.c.user_id == t.users.c.id)
            .where(t.marks.c.group_id == group_id, t.marks.c.state == MarkState.SUBMITTED)
            .order_by(t.users.c.name, t.users.c.id)
        )
        return [(user, mark) for user, mark in rows]

    def submitted_in_session(self, session_id: UUID) -> dict[UUID, list[tuple[User, Mark]]]:
        rows = self._session.execute(
            select(User, Mark)
            .join(t.marks, t.marks.c.user_id == t.users.c.id)
            .join(t.groups, t.groups.c.id == t.marks.c.group_id)
            .where(t.groups.c.session_id == session_id, t.marks.c.state == MarkState.SUBMITTED)
            .order_by(t.users.c.name, t.users.c.id)
        )
        found: dict[UUID, list[tuple[User, Mark]]] = {}
        for user, mark in rows:
            found.setdefault(mark.group_id, []).append((user, mark))
        return found

    def count_submitted(self, group_id: UUID) -> int:
        return (
            self._session.scalar(
                select(func.count())
                .select_from(t.marks)
                .where(t.marks.c.group_id == group_id, t.marks.c.state == MarkState.SUBMITTED)
            )
            or 0
        )

    def counts_in_session(self, session_id: UUID) -> dict[UUID, int]:
        rows = self._session.execute(
            select(t.marks.c.group_id, func.count())
            .join(t.groups, t.groups.c.id == t.marks.c.group_id)
            .where(t.groups.c.session_id == session_id, t.marks.c.state == MarkState.SUBMITTED)
            .group_by(t.marks.c.group_id)
        )
        return {group_id: count for group_id, count in rows}

    def counts_by_grader(self, session_id: UUID) -> dict[UUID, int]:
        rows = self._session.execute(
            select(t.marks.c.user_id, func.count())
            .join(t.groups, t.groups.c.id == t.marks.c.group_id)
            .where(t.groups.c.session_id == session_id, t.marks.c.state == MarkState.SUBMITTED)
            .group_by(t.marks.c.user_id)
        )
        return {user_id: count for user_id, count in rows}

    def own_states(self, session_id: UUID, user_id: UUID) -> dict[UUID, MarkState]:
        rows = self._session.execute(
            select(t.marks.c.group_id, t.marks.c.state)
            .join(t.groups, t.groups.c.id == t.marks.c.group_id)
            .where(t.groups.c.session_id == session_id, t.marks.c.user_id == user_id)
        )
        return {group_id: state for group_id, state in rows}


class SqlResults:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, result: Result) -> None:
        self._session.add(result)

    def result(self, group_id: UUID) -> Result | None:
        return self._session.scalar(
            select(Result)
            .where(t.results.c.group_id == group_id)
            .execution_options(populate_existing=True)
        )

    def is_finalised(self, group_id: UUID) -> bool:
        state = select(t.results.c.state).where(t.results.c.group_id == group_id)
        return self._session.scalar(state) is ResultState.FINALISED

    def finalised_in_session(self, session_id: UUID) -> dict[UUID, Result]:
        results = self._session.scalars(
            select(Result)
            .join(t.groups, t.groups.c.id == t.results.c.group_id)
            .where(t.groups.c.session_id == session_id, t.results.c.state == ResultState.FINALISED)
        )
        return {result.group_id: result for result in results}

    def states(self, session_id: UUID) -> dict[UUID, ResultState]:
        rows = self._session.execute(
            select(t.results.c.group_id, t.results.c.state)
            .join(t.groups, t.groups.c.id == t.results.c.group_id)
            .where(t.groups.c.session_id == session_id)
        )
        return {group_id: state for group_id, state in rows}


class SqlDrafts:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, draft: FeedbackDraft) -> None:
        self._session.add(draft)

    def waiting(self, group_id: UUID) -> FeedbackDraft | None:
        return self._session.scalar(
            select(FeedbackDraft)
            .where(
                t.feedback_drafts.c.group_id == group_id,
                t.feedback_drafts.c.state == DraftState.WAITING,
            )
            .execution_options(populate_existing=True)
        )

    def delete(self, draft: FeedbackDraft) -> None:
        """At once, because the database allows only one waiting draft at a time."""
        self._session.delete(draft)
        self._session.flush()


class SqlHistory:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, entry: HistoryEntry) -> None:
        self._session.add(entry)

    def entries(self, group_id: UUID) -> Sequence[HistoryEntry]:
        return self._session.scalars(
            select(HistoryEntry)
            .where(t.history.c.group_id == group_id)
            .order_by(t.history.c.created_at)
        ).all()
