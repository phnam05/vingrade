"""Database tables, and how they map to the objects in `grading.models`."""

from enum import StrEnum

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    MetaData,
    String,
    Table,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import registry

from vingrade.grading import models

metadata = MetaData(
    naming_convention={
        "ix": "ix_%(column_0_label)s",
        "uq": "uq_%(table_name)s_%(column_0_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s",
        "pk": "pk_%(table_name)s",
    }
)
mapper = registry(metadata=metadata)


def enum_type(kind: type[StrEnum]) -> Enum:
    """Store the value as text, so adding a value later needs no special migration."""
    return Enum(
        kind,
        native_enum=False,
        create_constraint=False,
        length=20,
        values_callable=lambda members: [member.value for member in members],
    )


def id_column() -> Column[object]:
    return Column("id", Uuid, primary_key=True)


def link_to(target: str, *, cascade: bool = False, index: bool = True) -> Column[object]:
    """A required foreign key, named after the table it points to."""
    name = {"users": "user_id", "courses": "course_id", "sessions": "session_id"}[target]
    rule = "CASCADE" if cascade else None
    return Column(
        name, Uuid, ForeignKey(f"{target}.id", ondelete=rule), nullable=False, index=index
    )


users = Table(
    "users",
    metadata,
    id_column(),
    Column("email", String(254), nullable=False, unique=True),
    Column("name", String(200), nullable=False),
    Column("can_create_courses", Boolean, nullable=False),
    Column("password_hash", String(200)),
)

account_links = Table(
    "account_links",
    metadata,
    id_column(),
    link_to("users", cascade=True),
    Column("purpose", enum_type(models.LinkPurpose), nullable=False),
    Column("token_hash", String(64), nullable=False, unique=True),
    Column("expires_at", DateTime(timezone=True), nullable=False),
    Column("created_at", DateTime(timezone=True), nullable=False),
    Column("created_by", Uuid, ForeignKey("users.id", ondelete="SET NULL")),
    Column("used_at", DateTime(timezone=True)),
)

sign_ins = Table(
    "sign_ins",
    metadata,
    id_column(),
    link_to("users", cascade=True),
    Column("token_hash", String(64), nullable=False, unique=True),
    Column("expires_at", DateTime(timezone=True), nullable=False),
)

sign_in_failures = Table(
    "sign_in_failures",
    metadata,
    id_column(),
    Column("email", String(254), nullable=False, index=True),
    Column("failed_at", DateTime(timezone=True), nullable=False),
)

courses = Table(
    "courses",
    metadata,
    id_column(),
    Column("name", String(200), nullable=False),
)

memberships = Table(
    "memberships",
    metadata,
    id_column(),
    link_to("courses", cascade=True, index=False),
    link_to("users"),
    Column("role", enum_type(models.Role), nullable=False),
    UniqueConstraint("course_id", "user_id"),
)

sessions = Table(
    "sessions",
    metadata,
    id_column(),
    link_to("courses", cascade=True),
    Column("name", String(200), nullable=False),
    Column("presentation_seconds", Integer, nullable=False),
    Column("qa_seconds", Integer, nullable=False),
)

grader_assignments = Table(
    "grader_assignments",
    metadata,
    id_column(),
    link_to("sessions", cascade=True, index=False),
    link_to("users"),
    UniqueConstraint("session_id", "user_id"),
)

mapper.map_imperatively(models.User, users)
mapper.map_imperatively(models.AccountLink, account_links)
mapper.map_imperatively(models.SignIn, sign_ins)
mapper.map_imperatively(models.Course, courses)
mapper.map_imperatively(models.Membership, memberships)
mapper.map_imperatively(models.GradingSession, sessions)
mapper.map_imperatively(models.GraderAssignment, grader_assignments)
