"""Loading and saving objects. Nothing here decides who may do something."""

from collections.abc import Sequence
from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import delete, func, insert, select, update
from sqlalchemy.orm import Session

from vingrade.data import tables as t
from vingrade.grading.models import AccountLink, Course, Membership, SignIn, User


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
