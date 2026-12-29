"""US-03: build a rubric. Also BR-7."""

from decimal import Decimal

import pytest

from conftest import Setup
from vingrade.grading.models import Criterion
from vingrade.grading.rubrics import format_points, parse_points

Form = dict[str, str]

VALID: Form = {
    "c0-name": "Content",
    "c0-max": "2",
    "c0-l0-points": "0",
    "c0-l0-description": "Missing",
    "c0-l1-points": "1",
    "c0-l1-description": "Partly there",
    "c0-l2-points": "2",
    "c0-l2-description": "Clear and complete",
}


def save(setup: Setup, form: Form, who: str = "mai") -> tuple[int, str]:
    answer = setup.as_(who).post(f"/sessions/{setup.session.id}/rubric", data=form)
    return answer.status_code, answer.text


def saved(setup: Setup) -> list[Criterion]:
    with setup.world.uow() as uow:
        return list(uow.rubrics.criteria(setup.session.id))


@pytest.fixture
def grading_started(setup: Setup) -> None:
    """The rubric is saved, and Duc has a draft without any score."""
    assert save(setup, VALID)[0] == 303
    group = setup.world.group(setup.session, 7, "Linh")
    setup.world.mark(group, setup.duc, draft=True)


# --- The scenarios of US-03 ---


def test_save_a_valid_rubric(setup: Setup) -> None:
    assert save(setup, VALID)[0] == 303

    seen_by_grader = setup.as_("duc").get(f"/sessions/{setup.session.id}/rubric").text
    for text in ("Content", "Missing", "Partly there", "Clear and complete"):
        assert text in seen_by_grader
    (criterion,) = saved(setup)
    assert criterion.max_points == 2
    assert [level.points for level in criterion.levels] == [0, 1, 2]


def test_reject_a_level_above_the_maximum(setup: Setup) -> None:
    status, text = save(setup, VALID | {"c0-l2-points": "3"})

    assert status == 400
    assert "Criterion 1 (Content), level 3: 3 points is more than the maximum of 2." in text
    assert "Clear and complete" in text  # nothing has to be typed again
    assert saved(setup) == []


@pytest.mark.parametrize(
    "change",
    [
        {"c0-l1-points": "1.5"},
        {"c0-max": "3"},
        {"c0-l3-points": "0.5", "c0-l3-description": "One more level"},
        {"c1-name": "X", "c1-max": "1"}
        | {"c1-l0-points": "0", "c1-l0-description": "a"}
        | {"c1-l1-points": "1", "c1-l1-description": "b"},
    ],
    ids=["points", "maximum", "new level", "new criterion"],
)
@pytest.mark.usefixtures("grading_started")
def test_the_rubric_is_locked_once_grading_starts(setup: Setup, change: Form) -> None:
    status, text = save(setup, VALID | change)

    assert status == 400
    assert "Grading has started" in text
    (criterion,) = saved(setup)
    assert criterion.max_points == 2
    assert [level.points for level in criterion.levels] == [0, 1, 2]


@pytest.mark.usefixtures("grading_started")
def test_correct_wording_after_grading_starts(setup: Setup) -> None:
    before = saved(setup)

    status, _ = save(setup, VALID | {"c0-l1-description": "Partly complete", "c0-name": "Contents"})

    assert status == 303
    after = saved(setup)
    assert after[0].name == "Contents"
    assert [level.description for level in after[0].levels][1] == "Partly complete"
    # The same criteria and levels, so every mark still points to them.
    assert [c.id for c in after] == [c.id for c in before]
    assert [x.id for x in after[0].levels] == [x.id for x in before[0].levels]
    assert "Partly complete" in setup.as_("duc").get(f"/sessions/{setup.session.id}/rubric").text


# --- Checks of what was typed ---


@pytest.mark.parametrize(
    ("change", "problem"),
    [
        ({"c0-name": " "}, "Criterion 1: enter a name"),
        ({"c0-name": "x" * 201}, "enter a name of up to 200"),
        ({"c0-max": "0"}, "enter the maximum points, more than 0"),
        ({"c0-max": "two"}, "enter the maximum points"),
        ({"c0-l1-points": "-1"}, "level 2: enter the points as a number"),
        ({"c0-l1-points": "2.0"}, "level 3: another level has the same points"),
        ({"c0-l1-description": ""}, "level 2: describe the level"),
        ({"c0-l1-description": "x" * 1001}, "level 2: the description is too long"),
    ],
)
def test_problems_are_explained(setup: Setup, change: Form, problem: str) -> None:
    status, text = save(setup, VALID | change)

    assert (status, problem in text) == (400, True)
    assert saved(setup) == []


def test_all_problems_are_listed_at_once(setup: Setup) -> None:
    _, text = save(setup, VALID | {"c0-name": "", "c0-l0-points": "x", "c0-l2-points": "5"})

    for problem in ("enter a name", "level 1: enter the points", "level 3: 5 points is more"):
        assert problem in text


def test_too_few_criteria_or_levels(setup: Setup) -> None:
    assert "Add 1 to 30 criteria" in save(setup, {"something": "else"})[1]
    one_level = {k: v for k, v in VALID.items() if "l1" not in k and "l2" not in k}
    assert "add 2 to 10 levels" in save(setup, one_level)[1]


def test_criteria_keep_the_order_of_the_page_and_levels_are_sorted(setup: Setup) -> None:
    second = {key.replace("c0", "c1005"): value for key, value in VALID.items()}
    first = {
        "c7-name": "Slides",
        "c7-max": "1,5",
        "c7-l9-points": "1,5",
        "c7-l9-description": "good",
        "c7-l1-points": "0",
        "c7-l1-description": "none",
    }

    save(setup, first | second)

    slides, content = saved(setup)
    assert (slides.name, content.name) == ("Slides", "Content")
    assert [level.points for level in slides.levels] == [0, Decimal("1.5")]


def test_replace_the_rubric_before_grading(setup: Setup) -> None:
    save(setup, VALID)
    save(setup, VALID | {"c0-name": "Delivery"})

    assert [criterion.name for criterion in saved(setup)] == ["Delivery"]


@pytest.mark.parametrize(("text", "shown"), [("2", "2"), ("2.50", "2.5"), ("10", "10"), ("0", "0")])
def test_read_and_show_points(text: str, shown: str) -> None:
    points = parse_points(text)
    assert points is not None
    assert format_points(points) == shown


@pytest.mark.parametrize("text", ["", "NaN", "1e3", "1000", "1.234", "+1", "٢"])
def test_refuse_unusual_numbers(text: str) -> None:
    assert parse_points(text) is None


# --- Permissions ---


def test_who_may_change_the_rubric(setup: Setup) -> None:
    people = ("nobody", "vy", "ha", "duc", "mai")

    assert [save(setup, VALID, who)[0] for who in people] == [401, 404, 404, 403, 303]


def test_who_may_see_the_rubric(setup: Setup) -> None:
    people = ("nobody", "vy", "ha", "duc", "mai")
    address = f"/sessions/{setup.session.id}/rubric"

    assert [setup.as_(who).get(address).status_code for who in people] == [303, 404, 404, 200, 200]


@pytest.mark.usefixtures("grading_started")
def test_the_order_in_which_levels_are_sent_does_not_matter(setup: Setup) -> None:
    names = [name for name in VALID if "-l" in name]
    reordered = {n: VALID[n] for n in VALID if n not in names} | {
        n: VALID[n] for n in reversed(names)
    }

    assert save(setup, reordered | {"c0-l0-description": "Not there"})[0] == 303
    assert [level.description for level in saved(setup)[0].levels] == [
        "Not there",
        "Partly there",
        "Clear and complete",
    ]
