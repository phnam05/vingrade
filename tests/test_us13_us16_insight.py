"""US-13 caution sign, US-14 history, US-15 progress and US-16 grader comparison."""

import html
import re
from decimal import Decimal
from fractions import Fraction

import pytest

from conftest import Clock, Setup
from vingrade.grading.insight import distribution, standard_deviation
from vingrade.grading.models import Criterion, Group, User
from vingrade.grading.scoring import disagreement
from vingrade.web.deps import signed


@pytest.fixture
def criteria(setup: Setup) -> list[Criterion]:
    return setup.world.rubric(setup.session, 5, 5)


def text_of(setup: Setup, address: str, who: str = "mai") -> str:
    answer = setup.as_(who).get(address)
    assert answer.status_code == 200, answer.text
    return html.unescape(answer.text)


def also_marks(setup: Setup) -> None:
    """Make the instructor a grader as well."""
    setup.as_("mai").post(f"/sessions/{setup.session.id}/graders", data={"email": setup.mai.email})


def add_grader(setup: Setup, name: str) -> User:
    person = setup.world.person(name)
    setup.as_("mai").post(f"/sessions/{setup.session.id}/graders", data={"email": person.email})
    return person


# --- US-13: caution sign ---


def test_flag_a_large_difference(setup: Setup, criteria: list[Criterion]) -> None:
    group = setup.world.group(setup.session, 7)
    khoa = add_grader(setup, "Khoa")
    setup.world.mark(group, setup.duc, "4.5", "4")
    setup.world.mark(group, setup.lan, "4", "4")
    setup.world.mark(group, khoa, "3", "3")

    assert "The totals differ by 2.5 points." in text_of(setup, f"/groups/{group.id}")
    assert "differ by 2.5" in text_of(setup, f"/sessions/{setup.session.id}")


def test_do_not_flag_the_limit_itself(setup: Setup, criteria: list[Criterion]) -> None:
    group = setup.world.group(setup.session, 8)
    setup.world.mark(group, setup.duc, "4", "4")
    setup.world.mark(group, setup.lan, "3", "3")

    assert 'id="caution"' not in text_of(setup, f"/groups/{group.id}")
    assert "differ by" not in text_of(setup, f"/sessions/{setup.session.id}")


@pytest.mark.parametrize(
    ("totals", "maximum", "expected"),
    [
        (["9", "6.99"], "10", "2.01"),
        (["9"], "10", None),
        ([], "10", None),
        (["5", "4"], "5", None),
        (["5", "3.9"], "5", "1.1"),
    ],
)
def test_disagreement(totals: list[str], maximum: str, expected: str | None) -> None:
    """The agent's own examples. Those of the test strategy are for Huy."""
    found = disagreement([Decimal(one) for one in totals], Decimal(maximum))
    assert found == (Decimal(expected) if expected else None)


def test_a_caution_sign_does_not_reveal_marks(setup: Setup, criteria: list[Criterion]) -> None:
    """A difference says something about other marks, so BR-1 applies to it as well."""
    group = setup.world.group(setup.session, 7)
    khoa = add_grader(setup, "Khoa")
    setattr(setup, "khoa", khoa)  # noqa: B010
    setup.world.mark(group, setup.duc, "5", "5")
    setup.world.mark(group, setup.lan, "1", "1")
    also_marks(setup)

    for who in ("khoa", "mai"):
        for address in (f"/groups/{group.id}", f"/sessions/{setup.session.id}"):
            assert "differ by" not in text_of(setup, address, who)
    assert "differ by 8" in text_of(setup, f"/groups/{group.id}", "duc")
    assert "differ by" not in text_of(setup, f"/sessions/{setup.session.id}", "duc")


# --- US-14: history ---


def revise(setup: Setup, group: Group, criteria: list[Criterion], *points: str) -> None:
    fields = {f"points-{one.id}": value for one, value in zip(criteria, points, strict=True)}
    fields[f"comment-{criteria[0].id}"] = "clear <b>slides</b>"
    answer = setup.as_("duc").post(f"/groups/{group.id}/mark", data=fields | {"submit": "yes"})
    assert answer.status_code == 303


@pytest.fixture
def revised(setup: Setup, clock: Clock, criteria: list[Criterion]) -> Group:
    """Duc changed the total for group 7 from 6 to 7."""
    group = setup.world.group(setup.session, 7)
    revise(setup, group, criteria, "3", "3")
    clock.forward(minutes=5)
    revise(setup, group, criteria, "4", "3")
    return group


def test_show_a_revised_mark(setup: Setup, clock: Clock, revised: Group) -> None:
    page = text_of(setup, f"/groups/{revised.id}/history")

    newest = page.split('<section class="card">')[1]
    assert "Duc" in newest and "revised" in newest
    assert clock.now.strftime("%d %b %Y, %H:%M:%S") in newest
    rows = re.findall(r"<tr><td>(.*?)</td><td.*?>(.*?)</td><td.*?>(.*?)</td></tr>", newest)
    assert rows == [("Total", "6", "7"), ("C1: points", "3", "4")]


def test_show_finalising_and_reopening(setup: Setup, revised: Group) -> None:
    mai = setup.as_("mai")
    fields = {"basis": "average", "comment": "Good talk", "confirmed": "yes"}
    mai.post(f"/groups/{revised.id}/finalise", data=fields)
    mai.post(f"/groups/{revised.id}/reopen", data={"reason": "Wrong group"})

    page = text_of(setup, f"/groups/{revised.id}/history")

    assert "Reason: Wrong group" in page
    assert '<td class="comment">finalised</td><td class="comment">grading</td>' in page
    assert "Good talk" in page


def test_hide_the_history_from_an_instructor_who_is_also_grading(
    setup: Setup, revised: Group, criteria: list[Criterion]
) -> None:
    mai = setup.as_("mai")
    fields = {"basis": "average", "comment": "Good talk", "confirmed": "yes"}
    mai.post(f"/groups/{revised.id}/finalise", data=fields)
    mai.post(f"/groups/{revised.id}/reopen", data={"reason": "Duc gave 7"})
    also_marks(setup)

    page = text_of(setup, f"/groups/{revised.id}/history")

    assert "Duc" in page and "revised" in page
    assert "Duc gave 7" not in page and "Good talk" not in page
    assert "You also mark this group." in page
    assert "<table>" not in page and "slides" not in page
    setup.world.mark(revised, setup.mai, "2", "2")
    assert "C1: points" in text_of(setup, f"/groups/{revised.id}/history")


def test_an_empty_history(setup: Setup, criteria: list[Criterion]) -> None:
    group = setup.world.group(setup.session, 7)
    assert "Nothing has been submitted yet." in text_of(setup, f"/groups/{group.id}/history")


def test_text_in_the_history_is_not_code(setup: Setup, revised: Group) -> None:
    assert "<b>slides</b>" not in setup.as_("mai").get(f"/groups/{revised.id}/history").text


# --- US-15: progress ---


def test_show_progress_without_revealing_marks(setup: Setup, criteria: list[Criterion]) -> None:
    for number in range(1, 33):
        group = setup.world.group(setup.session, number)
        if number <= 20:
            setup.world.mark(group, setup.duc, "4.5", "4.5")
        elif number == 21:
            setup.world.mark(group, setup.duc, "4", draft=True)
    also_marks(setup)

    page = text_of(setup, f"/sessions/{setup.session.id}/progress")

    assert "<td>Duc</td><td>20 of 32</td>" in page
    assert "<td>Lan</td><td>0 of 32</td>" in page
    assert "<td>Mai</td><td>0 of 32</td>" in page
    assert "4.5" not in page and ">9<" not in page


def test_progress_without_graders(setup: Setup) -> None:
    empty = setup.world.session(setup.course, name="Empty")
    assert "No graders yet." in text_of(setup, f"/sessions/{empty.id}/progress")


# --- US-16: comparison ---


def mark_all(setup: Setup, grader: User, points: list[str], numbers: range) -> None:
    with setup.world.uow() as uow:
        groups = {one.position: one for one in uow.groups.groups_of(setup.session.id)}
    for number in numbers:
        group = groups.get(number) or setup.world.group(setup.session, number)
        setup.world.mark(group, grader, *points[(number - 1) % len(points)].split())


def rows_of(page: str) -> dict[str, list[str]]:
    """The first table: name, average, difference, lowest, highest, spread."""
    table = page.split("<tbody>")[1].split("</tbody>")[0]
    rows = [re.findall(r"<td.*?>(.*?)</td>", row) for row in table.split("<tr>")[1:]]
    return {row[0]: row[1:] for row in rows}


def test_show_each_graders_pattern(setup: Setup, criteria: list[Criterion]) -> None:
    khoa = add_grader(setup, "Khoa")
    mark_all(setup, setup.duc, ["4 4", "3 3"], range(1, 33))  # 8 and 6
    mark_all(setup, setup.lan, ["5 4"], range(1, 33))  # always 9
    mark_all(setup, khoa, ["2 2", "3 2"], range(1, 33))  # 4 and 5

    page = text_of(setup, f"/sessions/{setup.session.id}/comparison")

    # The panel average is (7 + 9 + 4.5) / 3 = 6.833...
    assert "Based on the 32 groups" in page
    assert rows_of(page) == {
        "Duc": ["7", "+0.17", "6", "8", "1"],
        "Lan": ["9", "+2.17", "9", "9", "0"],
        "Khoa": ["4.5", "−2.33", "4", "5", "0.5"],
    }
    second = page.split("Number of groups by total")[1]
    assert re.findall(r'<td class="num">(\d+)</td>', second)[:5] == ["0", "0", "0", "16", "16"]


def test_compare_the_same_groups_only(setup: Setup, criteria: list[Criterion]) -> None:
    khoa = add_grader(setup, "Khoa")
    mark_all(setup, setup.duc, ["4 4"], range(1, 21))
    for grader in (setup.lan, khoa):
        mark_all(setup, grader, ["4 4"], range(1, 21))
        mark_all(setup, grader, ["1 1"], range(21, 33))
    address = f"/sessions/{setup.session.id}/comparison"

    page = text_of(setup, address)

    assert "Based on the 20 groups" in page
    assert {row[0] for row in rows_of(page).values()} == {"8"}
    # Without Duc, all 32 groups count.
    page = text_of(setup, f"{address}?grader={setup.lan.id}&grader={khoa.id}")
    assert "Based on the 32 groups" in page
    assert set(rows_of(page)) == {"Lan", "Khoa"}


def test_too_few_groups_to_compare(setup: Setup, criteria: list[Criterion]) -> None:
    mark_all(setup, setup.duc, ["4 4"], range(1, 10))
    mark_all(setup, setup.lan, ["4 4"], range(1, 5))
    address = f"/sessions/{setup.session.id}/comparison"

    page = text_of(setup, address)
    assert "At least 5 groups marked by every compared grader are needed. There are 4." in page
    assert "<table>" not in page

    mark_all(setup, setup.lan, ["4 4"], range(5, 6))
    assert "Based on the 5 groups" in text_of(setup, address)


def test_too_few_graders_to_compare(setup: Setup, criteria: list[Criterion]) -> None:
    mark_all(setup, setup.duc, ["4 4"], range(1, 10))
    page = text_of(setup, f"/sessions/{setup.session.id}/comparison")
    assert "At least 2 graders with submitted marks are needed." in page


def test_hide_the_comparison_of_groups_not_yet_marked(
    setup: Setup, criteria: list[Criterion]
) -> None:
    for grader in (setup.duc, setup.lan):
        mark_all(setup, grader, ["5 5"], range(1, 2))
        mark_all(setup, grader, ["3 3"], range(2, 7))
    also_marks(setup)
    address = f"/sessions/{setup.session.id}/comparison"
    assert "<table>" not in text_of(setup, address)

    mark_all(setup, setup.mai, ["3 3"], range(2, 7))

    page = text_of(setup, address)
    assert "Based on the 5 groups" in page
    assert {tuple(row[2:4]) for row in rows_of(page).values()} == {("6", "6")}


def test_numbers_of_the_comparison() -> None:
    totals = [Decimal(one) for one in ("0", "1.99", "2", "9.99", "10")]
    assert distribution(totals, Decimal(10)) == [2, 1, 0, 0, 2]
    assert standard_deviation([Decimal(2), Decimal(4)]) == 1
    assert [signed(Fraction(n, 8)) for n in (1, -1, 0)] == ["+0.13", "−0.13", "0"]
    assert signed(Fraction(-1, 1000)) == "0"


# --- Permissions ---


def test_only_instructors_of_the_course(setup: Setup, revised: Group) -> None:
    addresses = [f"/groups/{revised.id}/history"]
    addresses += [f"/sessions/{setup.session.id}/{name}" for name in ("progress", "comparison")]

    for who, status in {"nobody": 303, "vy": 404, "ha": 404, "duc": 403, "mai": 200}.items():
        client = setup.as_(who)
        assert [client.get(one).status_code for one in addresses] == [status] * 3, who
