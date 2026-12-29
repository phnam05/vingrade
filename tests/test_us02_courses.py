"""US-02: set up a course, its graders and time limits. Also BR-15.

The two scenarios about marks of removed and added graders are tested with marking and finalising,
and the time limit of a single group is tested with groups (US-05).
"""

import re

import pytest

from conftest import PASSWORD, InBackground, Setup
from vingrade.grading import accounts
from vingrade.grading.courses import format_limit, parse_limit
from vingrade.grading.errors import RuleError


def names_of_graders(setup: Setup) -> list[str]:
    with setup.world.uow() as uow:
        return [user.name for user in uow.courses.graders_of(setup.session.id)]


# --- The scenarios of US-02 ---


def test_assign_a_grader(setup: Setup) -> None:
    other = setup.world.course("Course C", setup.mai)
    khoa = setup.world.person("Khoa")

    answer = setup.as_("mai").post(
        f"/sessions/{setup.session.id}/graders", data={"email": khoa.email}
    )

    assert answer.status_code == 303
    client = setup.world.browser_of(khoa)
    assert client.get(f"/sessions/{setup.session.id}").status_code == 200
    assert client.get(f"/courses/{other.id}").status_code == 404
    assert "Course C" not in client.get("/").text


def test_graders_cannot_change_the_setup(setup: Setup) -> None:
    answer = setup.as_("duc").post(
        f"/sessions/{setup.session.id}/graders", data={"email": "x@example.com", "name": "X"}
    )

    assert answer.status_code == 403
    assert names_of_graders(setup) == ["Duc", "Lan"]


def test_a_removed_grader_cannot_open_the_session(setup: Setup) -> None:
    duc = setup.as_("duc")
    assert duc.get(f"/sessions/{setup.session.id}").status_code == 200

    setup.as_("mai").post(f"/sessions/{setup.session.id}/graders/{setup.duc.id}/remove")

    assert duc.get(f"/sessions/{setup.session.id}").status_code == 404
    assert duc.get(f"/courses/{setup.course.id}").status_code == 404
    assert names_of_graders(setup) == ["Lan"]


def test_set_time_limits(setup: Setup) -> None:
    data = {"name": "Finals", "presentation": "5", "qa": "3"}

    answer = setup.as_("mai").post(f"/sessions/{setup.session.id}", data=data)

    assert answer.status_code == 303
    assert "Presentations: 5:00, Q&amp;A: 3:00" in (
        setup.as_("duc").get(f"/sessions/{setup.session.id}").text
    )


# --- Courses and sessions ---


def test_create_a_course_and_a_session(setup: Setup) -> None:
    mai = setup.as_("mai")

    course = mai.post("/courses", data={"name": "  Physics  1 "}).headers["location"]
    session = mai.post(
        f"{course}/sessions", data={"name": "Demo day", "presentation": "2:40", "qa": "0"}
    ).headers["location"]

    assert "Physics 1" in mai.get("/").text
    assert "Demo day" in mai.get(course).text
    assert 'value="2:40"' in mai.get(session).text


def test_a_grader_sees_only_their_own_sessions(setup: Setup) -> None:
    setup.world.session(setup.course, setup.lan, name="Second round")

    assert "Second round" not in setup.as_("duc").get(f"/courses/{setup.course.id}").text
    assert "Second round" in setup.as_("lan").get(f"/courses/{setup.course.id}").text
    assert "Second round" in setup.as_("mai").get(f"/courses/{setup.course.id}").text


@pytest.mark.parametrize(
    ("text", "seconds"), [("5", 300), ("2:40", 160), (" 0:30 ", 30), ("180", 10800)]
)
def test_read_a_time_limit(text: str, seconds: int) -> None:
    assert parse_limit(text, "presentation") == seconds


@pytest.mark.parametrize("text", ["", "0", "-1", "5:60", "2.5", "181", "five", "180:01", "٥"])
def test_refuse_a_wrong_time_limit(text: str) -> None:
    with pytest.raises(RuleError, match="presentation time"):
        parse_limit(text, "presentation")


def test_show_a_time_limit() -> None:
    assert format_limit(160) == "2:40"
    assert format_limit(305) == "5:05"


# --- Graders ---


def test_a_new_grader_gets_an_activation_link(setup: Setup) -> None:
    answer = setup.as_("mai").post(
        f"/sessions/{setup.session.id}/graders",
        data={"email": "An@Example.com", "name": "An Le"},
    )
    link = re.search(r"http://testserver(/link/[\w-]+)", answer.text)
    assert link
    an = setup.as_("nobody")
    an.post(link[1], data={"password": PASSWORD, "repeated": PASSWORD})

    an.post("/sign-in", data={"email": "an@example.com", "password": PASSWORD})

    assert an.get(f"/sessions/{setup.session.id}").status_code == 200


@pytest.mark.parametrize(
    ("data", "problem"),
    [
        ({"email": "new@example.com", "name": ""}, "name for the new grader"),
        ({"email": "not an address", "name": "An"}, "valid email"),
        ({"email": "duc@example.com"}, "already a grader"),
    ],
)
def test_problems_when_adding_a_grader(setup: Setup, data: dict[str, str], problem: str) -> None:
    answer = setup.as_("mai").post(f"/sessions/{setup.session.id}/graders", data=data)

    assert answer.status_code == 400
    assert problem in answer.text
    assert names_of_graders(setup) == ["Duc", "Lan"]


def test_an_instructor_can_mark_too_and_stop_again(setup: Setup) -> None:
    mai = setup.as_("mai")
    mai.post(f"/sessions/{setup.session.id}/graders", data={"email": setup.mai.email})
    assert names_of_graders(setup) == ["Duc", "Lan", "Mai"]

    mai.post(f"/sessions/{setup.session.id}/graders/{setup.mai.id}/remove")

    assert names_of_graders(setup) == ["Duc", "Lan"]
    assert mai.get(f"/sessions/{setup.session.id}").status_code == 200


def test_a_grader_in_two_sessions_stays_in_the_course(setup: Setup) -> None:
    second = setup.world.session(setup.course, setup.duc, name="Second round")

    setup.as_("mai").post(f"/sessions/{setup.session.id}/graders/{setup.duc.id}/remove")

    assert setup.as_("duc").get(f"/sessions/{second.id}").status_code == 200


def test_remove_someone_who_is_not_a_grader(setup: Setup) -> None:
    address = f"/sessions/{setup.session.id}/graders/{setup.vy.id}/remove"

    assert setup.as_("mai").post(address).status_code == 404


def test_an_old_link_stops_working_when_the_grader_joins_another_course(setup: Setup) -> None:
    """Otherwise the first instructor could use it to open the second course."""
    now = setup.world.clock.now
    with setup.world.uow() as uow:
        link = accounts.link_for_grader(uow, setup.mai, setup.course.id, setup.duc.id, now)

    setup.as_("ha").post(
        f"/sessions/{setup.other_session.id}/graders", data={"email": setup.duc.email}
    )

    with setup.world.uow() as uow, pytest.raises(RuleError):
        accounts.usable_link(uow, link.token, now)


# --- Permissions: every person, every action (NFR-1) ---

PEOPLE = ("mai", "duc", "ha", "vy", "nobody")


@pytest.mark.parametrize(
    ("address", "data", "expected"),
    [
        ("/courses", {"name": "New"}, (303, 403, 303, 403, 401)),
        (
            "/courses/{course}/sessions",
            {"name": "New", "presentation": "5", "qa": "3"},
            (303, 403, 404, 404, 401),
        ),
        (
            "/sessions/{session}",
            {"name": "New", "presentation": "5", "qa": "3"},
            (303, 403, 404, 404, 401),
        ),
        (
            "/sessions/{session}/graders",
            {"email": "new@example.com", "name": "New"},
            (200, 403, 404, 404, 401),
        ),
        ("/sessions/{session}/graders/{lan}/remove", {}, (303, 403, 404, 404, 401)),
    ],
)
def test_who_may_change_the_setup(
    setup: Setup, address: str, data: dict[str, str], expected: tuple[int, ...]
) -> None:
    address = address.format(course=setup.course.id, session=setup.session.id, lan=setup.lan.id)
    # The instructor goes last, because their request really changes something.
    for who, status in reversed(list(zip(PEOPLE, expected, strict=True))):
        assert setup.as_(who).post(address, data=data).status_code == status, who


@pytest.mark.parametrize("address", ["/courses/{course}", "/sessions/{session}"])
def test_who_may_open_the_pages(setup: Setup, address: str) -> None:
    address = address.format(course=setup.course.id, session=setup.session.id)

    statuses = [setup.as_(who).get(address).status_code for who in PEOPLE]

    assert statuses == [200, 200, 404, 404, 303]


def test_one_person_can_have_two_roles(setup: Setup) -> None:
    """Ha teaches course B and grades in course A (FR-2)."""
    setup.as_("mai").post(f"/sessions/{setup.session.id}/graders", data={"email": setup.ha.email})
    ha = setup.as_("ha")
    data = {"name": "New name", "presentation": "5", "qa": "3"}

    assert ha.post(f"/sessions/{setup.session.id}", data=data).status_code == 403
    assert ha.post(f"/sessions/{setup.other_session.id}", data=data).status_code == 303


def test_an_unknown_session_is_not_found(setup: Setup) -> None:
    assert setup.as_("mai").get(f"/sessions/{setup.course.id}").status_code == 404
    assert setup.as_("mai").get("/sessions/7").status_code == 404


def test_a_grader_of_the_course_cannot_open_a_session_they_do_not_mark_in(setup: Setup) -> None:
    second = setup.world.session(setup.course, setup.lan, name="Second round")

    assert setup.as_("duc").get(f"/sessions/{second.id}").status_code == 404
    assert setup.as_("lan").get(f"/sessions/{second.id}").status_code == 200


def test_changes_to_the_people_of_a_course_wait_for_each_other(setup: Setup) -> None:
    """Duc is removed from two sessions at once. The last removal must end the membership."""
    second = setup.world.session(setup.course, setup.duc, name="Second round")
    with setup.world.uow() as uow:
        uow.courses.lock_course(setup.course.id)
        removals = [
            InBackground(
                lambda session=session, mai=setup.as_("mai"): mai.post(  # type: ignore[misc]
                    f"/sessions/{session.id}/graders/{setup.duc.id}/remove"
                )
            )
            for session in (setup.session, second)
        ]
        assert all(removal.is_waiting() for removal in removals)

    assert [removal.result().status_code for removal in removals] == [303, 303]
    assert setup.as_("duc").get(f"/courses/{setup.course.id}").status_code == 404
