"""US-01: activate an account and sign in. Also NFR-2."""

import re

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from conftest import PASSWORD, Clock, InBackground, World
from vingrade.grading import accounts
from vingrade.grading.errors import RuleError
from vingrade.grading.models import User
from vingrade.web.app import create_app
from vingrade.web.deps import COOKIE
from vingrade.web.settings import Settings


def new_instructor_link(world: World, email: str = "mai@example.com") -> str:
    with world.uow() as uow:
        token = accounts.create_instructor(uow, email, "Mai Tran", world.clock.now).token
    return f"/link/{token}"


def set_password(client: TestClient, link: str, password: str = PASSWORD) -> int:
    return client.post(link, data={"password": password, "repeated": password}).status_code


def try_sign_in(client: TestClient, email: str, password: str = PASSWORD) -> bool:
    answer = client.post("/sign-in", data={"email": email, "password": password})
    return answer.status_code == 303 and COOKIE in answer.cookies


def reset_link(answer_text: str) -> str:
    found = re.search(r"http://testserver(/link/[\w-]+)", answer_text)
    assert found
    return found[1]


# --- The scenarios of US-01 ---


def test_activate_with_a_valid_link(world: World, anonymous: TestClient) -> None:
    link = new_instructor_link(world)

    assert anonymous.get(link).status_code == 200
    assert set_password(anonymous, link) == 200
    assert try_sign_in(anonymous, "mai@example.com")
    assert "Mai Tran" in anonymous.get("/").text
    # The link cannot be used again.
    assert anonymous.get(link).status_code == 410
    assert set_password(anonymous, link, "another password") == 400
    assert not try_sign_in(anonymous, "mai@example.com", "another password")


def test_reject_an_expired_link(world: World, clock: Clock, anonymous: TestClient) -> None:
    link = new_instructor_link(world)
    clock.forward(days=7)

    answer = anonymous.get(link)

    assert answer.status_code == 410
    assert "Ask your instructor for a new one" in answer.text
    assert set_password(anonymous, link) == 400
    assert not try_sign_in(anonymous, "mai@example.com")


def test_link_works_until_just_before_it_expires(
    world: World, clock: Clock, anonymous: TestClient
) -> None:
    link = new_instructor_link(world)
    clock.forward(days=7, seconds=-1)

    assert set_password(anonymous, link) == 200


def test_reset_a_forgotten_password(app: FastAPI, world: World, anonymous: TestClient) -> None:
    mai, duc = world.person("Mai"), world.person("Duc")
    course = world.course("A", mai, duc)
    instructor = world.browser_of(mai)
    address = f"/courses/{course.id}/graders/{duc.id}/link"
    set_password(anonymous, reset_link(instructor.post(address).text))
    assert try_sign_in(anonymous, duc.email)

    link = reset_link(instructor.post(address).text)
    assert set_password(TestClient(app, headers=anonymous.headers), link, "a new password") == 200

    # Whoever was signed in with the old password is signed out.
    assert anonymous.get("/").status_code == 303
    assert not try_sign_in(anonymous, duc.email)
    assert try_sign_in(anonymous, duc.email, "a new password")
    assert anonymous.get(link).status_code == 410


def test_create_an_instructor_account(world: World) -> None:
    with world.uow() as uow:
        link = accounts.create_instructor(uow, " Mai@Example.com ", "Mai  Tran", world.clock.now)

    with world.uow() as uow:
        user = uow.accounts.user_by_email("mai@example.com")
        assert user is not None
        assert (user.name, user.can_create_courses, user.password_hash) == ("Mai Tran", True, None)
        assert accounts.usable_link(uow, link.token, world.clock.now)[1].id == user.id


# --- Links ---


def test_a_new_link_replaces_the_older_one(world: World, anonymous: TestClient) -> None:
    old, new = new_instructor_link(world), new_instructor_link(world)

    assert anonymous.get(old).status_code == 410
    assert anonymous.get(new).status_code == 200


def test_secrets_are_not_stored(world: World, anonymous: TestClient) -> None:
    link = new_instructor_link(world)
    set_password(anonymous, link)
    try_sign_in(anonymous, "mai@example.com")

    with world.uow() as uow:
        user = uow.accounts.user_by_email("mai@example.com")
        assert user is not None and user.password_hash is not None
        assert user.password_hash.startswith("$argon2id$")
        assert uow.accounts.link(link.removeprefix("/link/")) is None
        assert uow.accounts.sign_in(anonymous.cookies[COOKIE]) is None


@pytest.mark.parametrize(
    ("password", "repeated"), [("short", "short"), ("x" * 201, "x" * 201), (PASSWORD, "different")]
)
def test_a_bad_password_does_not_use_up_the_link(
    world: World, anonymous: TestClient, password: str, repeated: str
) -> None:
    link = new_instructor_link(world)

    answer = anonymous.post(link, data={"password": password, "repeated": repeated})

    assert answer.status_code == 400
    assert set_password(anonymous, link) == 200


def test_the_team_can_reset_any_account(world: World) -> None:
    mai = world.person("Mai")
    with world.uow() as uow:
        assert accounts.link_from_team(uow, mai.email, world.clock.now).user is not None
        with pytest.raises(RuleError):
            accounts.link_from_team(uow, "nobody@example.com", world.clock.now)


# --- Who may make a link for whom (FR-17) ---


@pytest.fixture
def people(world: World) -> dict[str, User]:
    """Mai teaches A with Duc and Lan. Ha teaches B, where Lan also grades."""
    everyone = {
        name: world.person(name, creates_courses=name in ("Mai", "Ha"))
        for name in ("Mai", "Duc", "Lan", "Ha")
    }
    everyone["A"] = world.course("A", everyone["Mai"], everyone["Duc"], everyone["Lan"])  # type: ignore[assignment]
    world.course("B", everyone["Ha"], everyone["Lan"])
    return everyone


@pytest.mark.parametrize(
    ("actor", "target", "status"),
    [
        ("Mai", "Duc", 200),
        ("Duc", "Lan", 403),  # a grader may not
        ("Ha", "Duc", 404),  # another course
        ("Mai", "Ha", 404),  # not in this course
        ("Mai", "Mai", 403),  # an instructor's account
        ("Mai", "Lan", 403),  # would also open course B
    ],
)
def test_who_may_make_a_link(
    world: World, people: dict[str, User], actor: str, target: str, status: int
) -> None:
    client = world.browser_of(people[actor])

    answer = client.post(f"/courses/{people['A'].id}/graders/{people[target].id}/link")

    assert answer.status_code == status
    assert ("/link/" in answer.text) == (status == 200)


def test_no_link_for_a_grader_who_can_create_courses(world: World) -> None:
    mai, ha = world.person("Mai"), world.person("Ha", creates_courses=True)
    course = world.course("A", mai, ha)

    answer = world.browser_of(mai).post(f"/courses/{course.id}/graders/{ha.id}/link")

    assert answer.status_code == 403


def test_not_signed_in_cannot_make_a_link(
    world: World, anonymous: TestClient, people: dict[str, User]
) -> None:
    answer = anonymous.post(f"/courses/{people['A'].id}/graders/{people['Duc'].id}/link")

    assert answer.status_code == 401


# --- Too many failed attempts (NFR-2) ---


@pytest.fixture
def mai(world: World, anonymous: TestClient) -> str:
    assert set_password(anonymous, new_instructor_link(world)) == 200
    return "mai@example.com"


def test_locked_after_five_failures_and_open_again_after_15_minutes(
    mai: str, clock: Clock, anonymous: TestClient
) -> None:
    for _ in range(5):
        assert not try_sign_in(anonymous, mai, "wrong password")

    assert not try_sign_in(anonymous, mai)  # the right password, but locked
    clock.forward(minutes=14, seconds=59)
    assert not try_sign_in(anonymous, mai)
    clock.forward(seconds=1)
    assert try_sign_in(anonymous, mai)


def test_four_failures_do_not_lock(mai: str, anonymous: TestClient) -> None:
    for _ in range(4):
        try_sign_in(anonymous, mai, "wrong password")

    assert try_sign_in(anonymous, mai)


def test_slow_failures_do_not_lock(mai: str, clock: Clock, anonymous: TestClient) -> None:
    for _ in range(5):
        try_sign_in(anonymous, mai, "wrong password")
        clock.forward(minutes=4)

    assert try_sign_in(anonymous, mai)


def test_a_successful_sign_in_forgets_the_failures(mai: str, anonymous: TestClient) -> None:
    for _ in range(2):
        for _ in range(4):
            try_sign_in(anonymous, mai, "wrong password")
        assert try_sign_in(anonymous, mai)


def test_the_answer_does_not_reveal_whether_an_account_exists(
    mai: str, anonymous: TestClient
) -> None:
    def answers(email: str) -> list[str]:
        data = {"email": email, "password": "wrong password"}
        return [
            anonymous.post("/sign-in", data=data).text.replace(email, "EMAIL") for _ in range(6)
        ]

    assert answers(mai) == answers("nobody@example.com")


# --- Being signed in ---


def test_sign_out_ends_the_sign_in_on_the_server(mai: str, anonymous: TestClient) -> None:
    try_sign_in(anonymous, mai)
    token = anonymous.cookies[COOKIE]

    assert anonymous.post("/sign-out").status_code == 303
    anonymous.cookies.set(COOKIE, token)  # someone kept the old cookie

    assert anonymous.get("/").headers["location"] == "/sign-in"


def test_a_sign_in_ends_after_12_hours(mai: str, clock: Clock, anonymous: TestClient) -> None:
    try_sign_in(anonymous, mai)
    clock.forward(hours=12)

    assert anonymous.get("/").headers["location"] == "/sign-in"


def test_sign_out_without_being_signed_in(anonymous: TestClient) -> None:
    assert anonymous.post("/sign-out").headers["location"] == "/sign-in"


def test_scripts_and_plain_http_cannot_read_the_cookie(
    mai: str, app: FastAPI, clock: Clock
) -> None:
    secure = create_app(Settings(database_url=app.state.settings.database_url))
    secure.state.clock = clock
    client = TestClient(secure, headers={"Origin": "http://testserver"}, follow_redirects=False)

    answer = client.post("/sign-in", data={"email": mai, "password": PASSWORD})

    cookie = answer.headers["set-cookie"].lower()
    assert "httponly" in cookie and "secure" in cookie and "samesite=lax" in cookie
    secure.state.engine.dispose()


@pytest.mark.parametrize("origin", [None, "https://evil.example", "null"])
def test_changes_sent_by_another_website_are_refused(
    mai: str, app: FastAPI, origin: str | None
) -> None:
    client = TestClient(app, headers={"Origin": origin} if origin else {}, follow_redirects=False)

    answer = client.post("/sign-in", data={"email": mai, "password": PASSWORD})

    assert answer.status_code == 403
    assert "set-cookie" not in answer.headers


def test_unknown_pages_are_not_found(anonymous: TestClient) -> None:
    assert anonymous.get("/nothing-here").status_code == 404
    assert anonymous.get("/sign-out").status_code == 405


@pytest.mark.parametrize("email", ["", "mai", "mai@home", "a b@example.com", "a@b@c.com"])
def test_invalid_email_addresses(email: str) -> None:
    with pytest.raises(RuleError):
        accounts.clean_email(email)


def test_too_long_values() -> None:
    with pytest.raises(RuleError):
        accounts.clean_email("a" * 250 + "@example.com")
    with pytest.raises(RuleError):
        accounts.clean_name("a" * 201)
    with pytest.raises(RuleError):
        accounts.clean_name("  ")


# --- Two requests at the same time (found by the permission reviewer) ---


def test_two_link_requests_at_once_leave_one_working_link(world: World) -> None:
    duc = world.person("Duc")
    now = world.clock.now
    with world.uow() as first:
        one = accounts.issue_link(first, duc, now)
        second = InBackground(
            lambda: accounts.link_from_team(world.uow().__enter__(), duc.email, now)
        )
        assert second.is_waiting()
        first.commit()
    two = second.result()

    with world.uow() as uow:
        assert accounts.usable_link(uow, two.token, now)
        with pytest.raises(RuleError):
            accounts.usable_link(uow, one.token, now)


def test_a_reset_waits_for_a_sign_in_that_is_being_checked(world: World) -> None:
    """Otherwise a sign-in with the old password could be saved just after the reset."""
    duc = world.person("Duc")
    now = world.clock.now
    with world.uow() as uow:
        token = accounts.link_from_team(uow, duc.email, now).token

    with world.uow() as checking:
        checking.accounts.lock_email(duc.email)
        hasher = world.app.state.hasher
        reset = InBackground(
            lambda: accounts.set_password(world.uow().__enter__(), hasher, token, PASSWORD, now)
        )
        assert reset.is_waiting()
    assert reset.result().email == duc.email


def test_who_made_a_link_is_kept(world: World, people: dict[str, User]) -> None:
    address = f"/courses/{people['A'].id}/graders/{people['Duc'].id}/link"
    for _ in range(2):
        world.browser_of(people["Mai"]).post(address)

    with world.uow() as uow:
        links = uow.accounts.links_of(people["Duc"].id)
        assert [link.created_by for link in links] == [people["Mai"].id] * 2
        assert [link.created_at for link in links] == [world.clock.now] * 2


def test_an_invented_link_does_not_work(anonymous: TestClient) -> None:
    assert anonymous.get("/link/made-up").status_code == 410
    assert set_password(anonymous, "/link/made-up") == 400
