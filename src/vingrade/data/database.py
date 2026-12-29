"""Database connection, transactions and migrations."""

from pathlib import Path
from types import TracebackType
from typing import Self

from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from vingrade.data.repositories import (
    SqlAccounts,
    SqlCourses,
    SqlDrafts,
    SqlGroups,
    SqlHistory,
    SqlMarks,
    SqlResults,
    SqlRubrics,
)


class SqlUnitOfWork:
    """One transaction. Leaving the block without `commit` undoes everything."""

    accounts: SqlAccounts
    courses: SqlCourses
    rubrics: SqlRubrics
    groups: SqlGroups
    marks: SqlMarks
    results: SqlResults
    history: SqlHistory
    drafts: SqlDrafts

    def __init__(self, sessions: sessionmaker[Session]) -> None:
        self._sessions = sessions

    def __enter__(self) -> Self:
        self._session = self._sessions()
        self.accounts = SqlAccounts(self._session)
        self.courses = SqlCourses(self._session)
        self.rubrics = SqlRubrics(self._session)
        self.groups = SqlGroups(self._session)
        self.marks = SqlMarks(self._session)
        self.results = SqlResults(self._session)
        self.history = SqlHistory(self._session)
        self.drafts = SqlDrafts(self._session)
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self._session.close()

    def commit(self) -> None:
        self._session.commit()

    def rollback(self) -> None:
        self._session.rollback()


def make_engine(url: str) -> Engine:
    """Accept the plain `postgresql://` address that hosting services give."""
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            url = "postgresql+psycopg://" + url.removeprefix(prefix)
    return create_engine(url, pool_pre_ping=True)


def make_sessions(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(engine, expire_on_commit=False)


def alembic_config(engine: Engine) -> Config:
    config = Config()
    config.set_main_option("script_location", str(Path(__file__).parent / "migrations"))
    config.attributes["engine"] = engine
    return config


def migrate(engine: Engine) -> None:
    """Bring the database to the newest version. Safe to run again."""
    command.upgrade(alembic_config(engine), "head")
