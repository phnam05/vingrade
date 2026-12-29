"""Database tables, and how they map to the objects in `grading.models`."""

from enum import StrEnum
from typing import Any
from uuid import UUID

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Dialect,
    Enum,
    ForeignKey,
    Index,
    Integer,
    MetaData,
    Numeric,
    String,
    Table,
    Text,
    TypeDecorator,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import registry, relationship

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
points_type = Numeric(5, 2)


def enum_type(kind: type[StrEnum]) -> Enum:
    """Store the value as text, so adding a value later needs no special migration."""
    return Enum(
        kind,
        native_enum=False,
        create_constraint=False,
        length=20,
        values_callable=lambda members: [member.value for member in members],
    )


class Notes(TypeDecorator[list[models.Note]]):
    """A list of notes in one JSON column."""

    impl = JSONB
    cache_ok = True

    def process_bind_param(self, value: list[models.Note] | None, dialect: Dialect) -> Any:
        return [
            {"text": one.text, "criterion": one.criterion_id and str(one.criterion_id)}
            for one in value or []
        ]

    def process_result_value(self, value: Any, dialect: Dialect) -> list[models.Note]:
        return [
            models.Note(one["text"], one["criterion"] and UUID(one["criterion"])) for one in value
        ]


class Sentences(TypeDecorator[list[models.Sentence]]):
    """A list of sentences in one JSON column."""

    impl = JSONB
    cache_ok = True

    def process_bind_param(self, value: list[models.Sentence] | None, dialect: Dialect) -> Any:
        return [
            {
                "text": one.text,
                "kind": one.kind.value,
                "criterion": one.criterion_id and str(one.criterion_id),
                "sources": list(one.sources),
            }
            for one in value or []
        ]

    def process_result_value(self, value: Any, dialect: Dialect) -> list[models.Sentence]:
        return [
            models.Sentence(
                one["text"],
                models.SentenceKind(one["kind"]),
                one["criterion"] and UUID(one["criterion"]),
                tuple(one["sources"]),
            )
            for one in value
        ]


def id_column() -> Column[object]:
    return Column("id", Uuid, primary_key=True)


def link_to(target: str, *, cascade: bool = False, index: bool = True) -> Column[object]:
    """A required foreign key, named after the table it points to."""
    name = {
        "users": "user_id",
        "courses": "course_id",
        "sessions": "session_id",
        "groups": "group_id",
        "criteria": "criterion_id",
        "marks": "mark_id",
        "results": "result_id",
    }[target]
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

criteria = Table(
    "criteria",
    metadata,
    id_column(),
    link_to("sessions", cascade=True),
    Column("name", String(200), nullable=False),
    Column("max_points", points_type, nullable=False),
    Column("position", Integer, nullable=False),
)

levels = Table(
    "levels",
    metadata,
    id_column(),
    link_to("criteria", cascade=True),
    Column("points", points_type, nullable=False),
    Column("description", String(1000), nullable=False),
)

groups = Table(
    "groups",
    metadata,
    id_column(),
    link_to("sessions", cascade=True),
    Column("name", String(200), nullable=False),
    Column("position", Integer, nullable=False),
    Column("presentation_seconds", Integer),
    Column("qa_seconds", Integer),
)

students = Table(
    "students",
    metadata,
    id_column(),
    link_to("groups", cascade=True),
    Column("name", String(200), nullable=False),
    Column("position", Integer, nullable=False),
    Column("canvas_id", String(100)),
    Column("school_id", String(100)),
)

# No cascade on groups and criteria: the database refuses to delete anything that has a mark.
marks = Table(
    "marks",
    metadata,
    id_column(),
    link_to("groups", index=False),
    link_to("users"),
    Column("state", enum_type(models.MarkState), nullable=False),
    Column("overall_comment", Text, nullable=False),
    Column("submitted_at", DateTime(timezone=True)),
    Column("updated_at", DateTime(timezone=True), nullable=False),
    UniqueConstraint("group_id", "user_id"),
)

criterion_scores = Table(
    "criterion_scores",
    metadata,
    id_column(),
    link_to("marks", cascade=True, index=False),
    link_to("criteria"),
    Column("points", points_type),
    Column("comment", Text, nullable=False),
    UniqueConstraint("mark_id", "criterion_id"),
)

results = Table(
    "results",
    metadata,
    id_column(),
    Column("group_id", Uuid, ForeignKey("groups.id", ondelete="CASCADE"), nullable=False),
    Column("state", enum_type(models.ResultState), nullable=False),
    Column("final_comment", Text, nullable=False),
    Column("change_reason", Text, nullable=False),
    UniqueConstraint("group_id"),
)

final_scores = Table(
    "final_scores",
    metadata,
    id_column(),
    link_to("results", cascade=True, index=False),
    link_to("criteria"),
    Column("points", points_type, nullable=False),
    UniqueConstraint("result_id", "criterion_id"),
)

# The database itself refuses to change or delete these rows (see migration 0004).
history = Table(
    "history",
    metadata,
    id_column(),
    link_to("groups"),
    link_to("users", index=False),
    Column("action", enum_type(models.Action), nullable=False),
    Column("created_at", DateTime(timezone=True), nullable=False),
    Column("old_values", JSONB(none_as_null=True)),
    Column("new_values", JSONB, nullable=False),
    Column("reason", Text, nullable=False),
)

feedback_drafts = Table(
    "feedback_drafts",
    metadata,
    id_column(),
    Column("group_id", Uuid, ForeignKey("groups.id", ondelete="CASCADE"), nullable=False),
    Column("created_by", Uuid, ForeignKey("users.id"), nullable=False),
    Column("created_at", DateTime(timezone=True), nullable=False),
    Column("state", enum_type(models.DraftState), nullable=False),
    # Notes and sentences are always read and written together with their draft.
    Column("notes", Notes, nullable=False),
    Column("sentences", Sentences, nullable=False),
)
# At most one waiting draft for each group, guaranteed by the database.
Index(
    "uq_feedback_drafts_waiting",
    feedback_drafts.c.group_id,
    unique=True,
    postgresql_where=feedback_drafts.c.state == models.DraftState.WAITING,
)

mapper.map_imperatively(models.User, users)
mapper.map_imperatively(models.AccountLink, account_links)
mapper.map_imperatively(models.SignIn, sign_ins)
mapper.map_imperatively(models.Course, courses)
mapper.map_imperatively(models.Membership, memberships)
mapper.map_imperatively(models.GradingSession, sessions)
mapper.map_imperatively(models.GraderAssignment, grader_assignments)
mapper.map_imperatively(models.Level, levels)
mapper.map_imperatively(
    models.Criterion,
    criteria,
    properties={
        "levels": relationship(
            models.Level, order_by=levels.c.points, cascade="all, delete-orphan", lazy="selectin"
        )
    },
)
mapper.map_imperatively(models.Student, students)
mapper.map_imperatively(
    models.Group,
    groups,
    properties={
        "students": relationship(
            models.Student,
            order_by=students.c.position,
            cascade="all, delete-orphan",
            lazy="selectin",
        )
    },
)
mapper.map_imperatively(models.CriterionScore, criterion_scores)
mapper.map_imperatively(
    models.Mark,
    marks,
    properties={
        "scores": relationship(models.CriterionScore, cascade="all, delete-orphan", lazy="selectin")
    },
)
mapper.map_imperatively(models.HistoryEntry, history)
mapper.map_imperatively(models.FinalScore, final_scores)
mapper.map_imperatively(
    models.Result,
    results,
    properties={
        "scores": relationship(models.FinalScore, cascade="all, delete-orphan", lazy="selectin")
    },
)
mapper.map_imperatively(models.FeedbackDraft, feedback_drafts)
