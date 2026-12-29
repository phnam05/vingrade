"""Accounts, sign-in and single-use links (US-01, NFR-2)."""

import hashlib
import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import UUID

from vingrade.grading.access import course_access
from vingrade.grading.errors import NotAllowedError, NotFoundError, RuleError
from vingrade.grading.models import AccountLink, LinkPurpose, Role, SignIn, User
from vingrade.grading.ports import PasswordHasher, UnitOfWork

MAX_FAILURES = 5
LOCK_TIME = timedelta(minutes=15)
SIGN_IN_LASTS = timedelta(hours=12)
LINK_LASTS = {LinkPurpose.ACTIVATE: timedelta(days=7), LinkPurpose.RESET: timedelta(days=1)}
MIN_PASSWORD, MAX_PASSWORD = 10, 200

LINK_PROBLEM = "This link has expired or was already used. Ask your instructor for a new one."
SIGN_IN_PROBLEM = "The email or password is not correct."
LOCKED_PROBLEM = "Too many failed attempts. Try again in 15 minutes."


@dataclass(frozen=True)
class NewLink:
    """The secret is shown once, to whoever created the link. The database keeps only a hash."""

    user: User
    purpose: LinkPurpose
    token: str


def hash_token(token: str) -> str:
    """A fast hash is enough here: the secret is long and random, unlike a password."""
    return hashlib.sha256(token.encode()).hexdigest()


def clean_email(email: str) -> str:
    cleaned = email.strip().lower()
    name, _, domain = cleaned.partition("@")
    if not name or "." not in domain or "@" in domain or any(c.isspace() for c in cleaned):
        raise RuleError("Enter a valid email address.")
    if len(cleaned) > 254:
        raise RuleError("The email address is too long.")
    return cleaned


def clean_name(name: str, what: str = "name") -> str:
    cleaned = " ".join(name.split())
    if not cleaned:
        raise RuleError(f"Enter a {what}.")
    if len(cleaned) > 200:
        raise RuleError(f"The {what} is too long (200 characters at most).")
    return cleaned


def issue_link(
    uow: UnitOfWork, user: User, now: datetime, created_by: User | None = None
) -> NewLink:
    """Create a link that sets a password. It replaces the user's older links."""
    uow.accounts.lock_email(user.email)
    purpose = LinkPurpose.ACTIVATE if user.password_hash is None else LinkPurpose.RESET
    token = secrets.token_urlsafe(32)
    uow.accounts.replace_link(
        AccountLink(
            user_id=user.id,
            purpose=purpose,
            token_hash=hash_token(token),
            expires_at=now + LINK_LASTS[purpose],
            created_at=now,
            created_by=created_by.id if created_by else None,
        )
    )
    return NewLink(user=user, purpose=purpose, token=token)


def create_instructor(uow: UnitOfWork, email: str, name: str, now: datetime) -> NewLink:
    """Setup command (FR-18). For an existing account, allow courses and make a new link."""
    email, name = clean_email(email), clean_name(name)
    user = uow.accounts.user_by_email(email)
    if user is None:
        user = User(email=email, name=name)
        uow.accounts.add_user(user)
    user.can_create_courses = True
    link = issue_link(uow, user, now)
    uow.commit()
    return link


def link_from_team(uow: UnitOfWork, email: str, now: datetime) -> NewLink:
    """A link for any account, for the command that only the team can run."""
    user = uow.accounts.user_by_email(clean_email(email))
    if user is None:
        raise RuleError("There is no account with this email address.")
    link = issue_link(uow, user, now)
    uow.commit()
    return link


def link_for_grader(
    uow: UnitOfWork, actor: User, course_id: UUID, grader_id: UUID, now: datetime
) -> NewLink:
    """Let an instructor make an activation or reset link for a grader (FR-17).

    Whoever holds the link can sign in as the grader. An instructor must therefore not get one
    for somebody who also has access to things the instructor cannot reach.
    """
    access = course_access(uow, actor, course_id)
    access.require_instructor()
    membership = uow.courses.membership(course_id, grader_id)
    grader = uow.accounts.user(grader_id)
    if membership is None or grader is None:
        raise NotFoundError
    if membership.role is not Role.GRADER or grader.can_create_courses:
        raise NotAllowedError("You can only make links for graders, not for instructors.")
    for other in uow.courses.memberships_of(grader_id):
        mine = uow.courses.membership(other.course_id, actor.id)
        if mine is None or mine.role is not Role.INSTRUCTOR:
            raise NotAllowedError(
                "This person also works in another instructor's course. "
                "Ask the VinGrade team to make the link."
            )
    link = issue_link(uow, grader, now, actor)
    uow.commit()
    return link


def usable_link(uow: UnitOfWork, token: str, now: datetime) -> tuple[AccountLink, User]:
    """The link and its owner, or an explanation why it does not work."""
    link = uow.accounts.link(hash_token(token))
    user = uow.accounts.user(link.user_id) if link else None
    if user is not None:
        # Wait for any other request about this account, then look at the link again.
        uow.accounts.lock_email(user.email)
        link = uow.accounts.link(hash_token(token))
    if link is None or user is None or link.used_at is not None or now >= link.expires_at:
        raise RuleError(LINK_PROBLEM)
    return link, user


def set_password(
    uow: UnitOfWork, hasher: PasswordHasher, token: str, password: str, now: datetime
) -> User:
    """Use a link. This also ends every open sign-in and lifts a lock on the account."""
    link, user = usable_link(uow, token, now)
    if not MIN_PASSWORD <= len(password) <= MAX_PASSWORD:
        raise RuleError(f"Use a password of {MIN_PASSWORD} to {MAX_PASSWORD} characters.")
    user.password_hash = hasher.hash(password)
    link.used_at = now
    uow.accounts.delete_sign_ins_of(user.id)
    uow.accounts.clear_failures(user.email)
    uow.commit()
    return user


def is_locked(uow: UnitOfWork, email: str, now: datetime) -> bool:
    """Locked for 15 minutes after the fifth failure within 15 minutes (NFR-2)."""
    failures = uow.accounts.latest_failures(email, MAX_FAILURES)
    if len(failures) < MAX_FAILURES:
        return False
    newest, oldest = failures[0], failures[-1]
    return newest - oldest <= LOCK_TIME and now - newest < LOCK_TIME


def sign_in(
    uow: UnitOfWork, hasher: PasswordHasher, email: str, password: str, now: datetime
) -> str:
    """Return the secret for the browser's cookie, or raise if the person cannot sign in.

    An unknown address behaves exactly like a wrong password.
    """
    email = email.strip().lower()[:254]
    uow.accounts.lock_email(email)
    if is_locked(uow, email, now):
        raise RuleError(LOCKED_PROBLEM)
    user = uow.accounts.user_by_email(email)
    matches = hasher.matches(user.password_hash if user else None, password)
    if user is None or not matches:
        uow.accounts.add_failure(email, now)
        uow.commit()
        raise RuleError(SIGN_IN_PROBLEM)
    uow.accounts.clear_failures(email)
    token = secrets.token_urlsafe(32)
    uow.accounts.add_sign_in(
        SignIn(user_id=user.id, token_hash=hash_token(token), expires_at=now + SIGN_IN_LASTS)
    )
    uow.commit()
    return token


def signed_in_user(uow: UnitOfWork, token: str, now: datetime) -> User | None:
    found = uow.accounts.sign_in(hash_token(token))
    if found is None or now >= found.expires_at:
        return None
    return uow.accounts.user(found.user_id)


def sign_out(uow: UnitOfWork, token: str) -> None:
    uow.accounts.delete_sign_in(hash_token(token))
    uow.commit()
