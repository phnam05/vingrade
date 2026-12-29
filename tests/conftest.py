"""Shared test setup: a real PostgreSQL database, a clock we control, and signed-in browsers."""

import socket
import tempfile
import threading
import time
from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path

import pixeltable_pgserver
import pytest
import uvicorn
from fastapi import FastAPI
from fastapi.testclient import TestClient
from playwright.sync_api import Browser, sync_playwright
from sqlalchemy import text

from vingrade.data.database import SqlUnitOfWork, make_engine, migrate
from vingrade.data.tables import metadata
from vingrade.grading.accounts import hash_token
from vingrade.grading.models import (
    Course,
    Criterion,
    CriterionScore,
    GraderAssignment,
    GradingSession,
    Group,
    Level,
    Mark,
    MarkState,
    Membership,
    Role,
    SignIn,
    Student,
    User,
)
from vingrade.web.app import create_app
from vingrade.web.deps import COOKIE
from vingrade.web.settings import Settings

PASSWORD = "a long test password"  # noqa: S105 (invented, only used in tests)


@dataclass
class Clock:
    now: datetime = field(default_factory=lambda: datetime(2027, 1, 4, 9, 0, tzinfo=UTC))

    def __call__(self) -> datetime:
        return self.now

    def forward(self, **amount: float) -> None:
        self.now += timedelta(**amount)


@pytest.fixture(scope="session")
def database_url() -> Iterator[str]:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        server = pixeltable_pgserver.get_server(Path(folder) / "db")
        url: str = server.get_uri()
        engine = make_engine(url)
        migrate(engine)
        engine.dispose()
        yield url
        server.cleanup()


@pytest.fixture
def clock() -> Clock:
    return Clock()


@pytest.fixture
def app(database_url: str, clock: Clock) -> Iterator[FastAPI]:
    """The app with an empty database."""
    app = create_app(Settings(database_url=database_url, secure_cookies=False))
    app.state.clock = clock
    names = ", ".join(table.name for table in metadata.sorted_tables)
    with app.state.engine.begin() as connection:
        connection.execute(text(f"TRUNCATE {names} CASCADE"))
    yield app
    app.state.engine.dispose()


@pytest.fixture
def new_uow(app: FastAPI) -> Callable[[], SqlUnitOfWork]:
    """A separate transaction, for preparing data and for checking what was really saved."""
    return lambda: SqlUnitOfWork(app.state.sessions)


def browser(app: FastAPI) -> TestClient:
    """A browser that says, as real ones do, that changes come from our own page."""
    return TestClient(app, headers={"Origin": "http://testserver"}, follow_redirects=False)


@pytest.fixture
def anonymous(app: FastAPI) -> TestClient:
    return browser(app)


class InBackground[T]:
    """Runs a second request at the same time, to test that it waits for the first one."""

    def __init__(self, work: Callable[[], T]) -> None:
        self._pool = ThreadPoolExecutor(max_workers=1)
        self._future = self._pool.submit(work)

    def is_waiting(self) -> bool:
        try:
            self._future.result(timeout=0.7)
        except TimeoutError:
            return True
        return False

    def result(self) -> T:
        try:
            return self._future.result(timeout=10)
        finally:
            self._pool.shutdown()


class World:
    """Short ways to prepare people and courses. All names are invented."""

    def __init__(self, app: FastAPI, clock: Clock) -> None:
        self.app = app
        self.clock = clock

    def uow(self) -> SqlUnitOfWork:
        return SqlUnitOfWork(self.app.state.sessions)

    def person(self, name: str, *, creates_courses: bool = False) -> User:
        user = User(
            email=f"{name.lower().replace(' ', '.')}@example.com",
            name=name,
            can_create_courses=creates_courses,
        )
        with self.uow() as uow:
            uow.accounts.add_user(user)
            uow.commit()
        return user

    def browser_of(self, user: User) -> TestClient:
        client = browser(self.app)
        token = f"token-of-{user.id}"
        with self.uow() as uow:
            if uow.accounts.sign_in(hash_token(token)) is None:
                expires = self.clock.now + timedelta(hours=12)
                uow.accounts.add_sign_in(
                    SignIn(user_id=user.id, token_hash=hash_token(token), expires_at=expires)
                )
                uow.commit()
        client.cookies.set(COOKIE, token)
        return client

    def course(self, name: str, instructor: User, *graders: User) -> Course:
        course = Course(name=name)
        with self.uow() as uow:
            uow.courses.add_course(course)
            uow.courses.add_membership(Membership(course.id, instructor.id, Role.INSTRUCTOR))
            for grader in graders:
                uow.courses.add_membership(Membership(course.id, grader.id, Role.GRADER))
            uow.commit()
        return course

    def session(self, course: Course, *graders: User, name: str = "Finals") -> GradingSession:
        session = GradingSession(course.id, name)
        with self.uow() as uow:
            uow.courses.add_session(session)
            for grader in graders:
                uow.courses.add_assignment(GraderAssignment(session.id, grader.id))
            uow.commit()
        return session

    def rubric(self, session: GradingSession, *maximums: int) -> list[Criterion]:
        """Criteria called C1, C2 and so on, with a level for every half point."""
        criteria = [
            Criterion(
                session.id,
                f"C{number}",
                Decimal(maximum),
                number,
                [Level(Decimal(half) / 2, f"{half}/2 points") for half in range(maximum * 2 + 1)],
            )
            for number, maximum in enumerate(maximums, start=1)
        ]
        with self.uow() as uow:
            uow.rubrics.replace(session.id, criteria)
            uow.commit()
        return criteria

    def group(self, session: GradingSession, number: int, *students: str) -> Group:
        members = [Student(name, position) for position, name in enumerate(students, start=1)]
        group = Group(session.id, f"Group {number}", number, students=members)
        with self.uow() as uow:
            uow.groups.add(group)
            uow.commit()
        return group

    def mark(
        self,
        group: Group,
        grader: User,
        *points: str,
        draft: bool = False,
        comment: str = "",
        notes: tuple[str, ...] = (),
    ) -> Mark:
        """Points and notes follow the order of the rubric. An empty text means not scored."""
        with self.uow() as uow:
            criteria = uow.rubrics.criteria(group.session_id)
            scores = [
                CriterionScore(
                    criterion.id,
                    Decimal(points[i]) if i < len(points) and points[i] else None,
                    notes[i] if i < len(notes) else "",
                )
                for i, criterion in enumerate(criteria)
            ]
            mark = Mark(
                group.id,
                grader.id,
                updated_at=self.clock.now,
                state=MarkState.DRAFT if draft else MarkState.SUBMITTED,
                overall_comment=comment,
                submitted_at=None if draft else self.clock.now,
                scores=scores,
            )
            uow.marks.add(mark)
            uow.commit()
        return mark


@dataclass
class Setup:
    """Mai teaches course A, where Duc and Lan grade. Ha teaches course B, where Vy grades."""

    world: World
    mai: User
    duc: User
    lan: User
    ha: User
    vy: User
    course: Course
    session: GradingSession
    other_session: GradingSession

    def as_(self, who: str) -> TestClient:
        """A browser of one of the people, or of "nobody"."""
        if who == "nobody":
            return browser(self.world.app)
        user: User = getattr(self, who)
        return self.world.browser_of(user)


@pytest.fixture
def setup(world: World) -> Setup:
    mai, ha = (world.person(name, creates_courses=True) for name in ("Mai", "Ha"))
    duc, lan, vy = (world.person(name) for name in ("Duc", "Lan", "Vy"))
    course = world.course("Course A", mai, duc, lan)
    other = world.course("Course B", ha, vy)
    return Setup(
        world=world,
        mai=mai,
        duc=duc,
        lan=lan,
        ha=ha,
        vy=vy,
        course=course,
        session=world.session(course, duc, lan),
        other_session=world.session(other, vy, name="Other finals"),
    )


@pytest.fixture
def world(app: FastAPI, clock: Clock) -> World:
    return World(app, clock)


# --- For the tests in `browser`: a real browser and a real server ---


@pytest.fixture(scope="session")
def chromium() -> Iterator[Browser]:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        yield browser
        browser.close()


@pytest.fixture
def server(setup: Setup) -> Iterator[str]:
    """The real app on a free port, with the test database."""
    with socket.socket() as free:
        free.bind(("127.0.0.1", 0))
        port = free.getsockname()[1]
    running = uvicorn.Server(uvicorn.Config(setup.world.app, port=port, log_level="warning"))
    thread = threading.Thread(target=running.run)
    thread.start()
    while not running.started:
        time.sleep(0.05)
    yield f"http://127.0.0.1:{port}"
    running.should_exit = True
    thread.join()
