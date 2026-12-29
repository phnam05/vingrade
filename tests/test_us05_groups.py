"""US-05: correct groups. Also the scenario of US-02 about one group's time limit."""

from uuid import UUID, uuid4

import pytest

from conftest import InBackground, Setup
from vingrade.grading import groups as rules
from vingrade.grading.models import Group


@pytest.fixture
def groups(setup: Setup) -> dict[int, Group]:
    """Groups 3, 4, 11 and 12, in this order."""
    setup.world.rubric(setup.session, 2)
    members = {3: ("Linh", "An"), 4: ("Binh",), 11: ("Chi", "Dung"), 12: ("Giang",)}
    result = {}
    for position, (number, names) in enumerate(members.items(), start=1):
        group = setup.world.group(setup.session, number, *names)
        with setup.world.uow() as uow:
            saved = uow.groups.group(group.id)
            assert saved is not None
            saved.position = position
            uow.commit()
        result[number] = group
    return result


def now(setup: Setup) -> dict[str, list[str]]:
    """The groups in presentation order, with their students."""
    with setup.world.uow() as uow:
        saved = uow.groups.groups_of(setup.session.id)
        assert [group.position for group in saved] == list(range(1, len(saved) + 1))
        for group in saved:
            assert [s.position for s in group.students] == list(range(1, len(group.students) + 1))
        return {group.name: [student.name for student in group.students] for group in saved}


def post(setup: Setup, address: str, who: str = "mai", **data: object) -> tuple[int, str]:
    answer = setup.as_(who).post(address, data={key: str(value) for key, value in data.items()})
    return answer.status_code, answer.text


def student(group: Group, name: str) -> UUID:
    return next(student.id for student in group.students if student.name == name)


# --- The scenarios of US-05 ---


def test_merge_two_unmarked_groups(setup: Setup, groups: dict[int, Group]) -> None:
    assert post(setup, f"/groups/{groups[12].id}/merge", into=groups[11].id)[0] == 303

    assert now(setup) == {
        "Group 3": ["Linh", "An"],
        "Group 4": ["Binh"],
        "Group 11": ["Chi", "Dung", "Giang"],
    }
    assert "Group 12" not in setup.as_("duc").get(f"/sessions/{setup.session.id}").text


@pytest.mark.parametrize("marked", [11, 12])
@pytest.mark.parametrize("draft", [True, False])
def test_protect_existing_marks(
    setup: Setup, groups: dict[int, Group], marked: int, draft: bool
) -> None:
    before = now(setup)
    setup.world.mark(groups[marked], setup.duc, "1", draft=draft)

    status, text = post(setup, f"/groups/{groups[12].id}/merge", into=groups[11].id)

    assert status == 400
    if draft:  # a draft is private, so nobody is named (BR-2)
        assert f"A grader has already started to mark Group {marked}." in text
        assert "Duc" not in text
    else:
        assert f"Group {marked} already has marks from Duc." in text
    assert now(setup) == before


def test_move_a_student(setup: Setup, groups: dict[int, Group]) -> None:
    linh = student(groups[3], "Linh")

    address = f"/groups/{groups[3].id}/students/{linh}/move"
    assert post(setup, address, into=groups[4].id)[0] == 303

    assert now(setup) == {
        "Group 3": ["An"],
        "Group 4": ["Binh", "Linh"],
        "Group 11": ["Chi", "Dung"],
        "Group 12": ["Giang"],
    }


def test_change_the_presentation_order(setup: Setup, groups: dict[int, Group]) -> None:
    mark = setup.world.mark(groups[4], setup.duc, "1.5")

    assert post(setup, f"/groups/{groups[4].id}/position", position=1)[0] == 303

    assert list(now(setup)) == ["Group 4", "Group 3", "Group 11", "Group 12"]
    page = setup.as_("duc").get(f"/sessions/{setup.session.id}").text
    assert page.index("Group 4") < page.index("Group 3")
    with setup.world.uow() as uow:
        assert [grader.name for grader, _ in uow.marks.submitted(mark.group_id)] == ["Duc"]


def test_add_a_late_student(setup: Setup, groups: dict[int, Group]) -> None:
    status, _ = post(setup, f"/groups/{groups[3].id}/students", name="Khoa", school_id="V9")

    assert status == 303
    assert now(setup)["Group 3"] == ["Linh", "An", "Khoa"]


def test_remove_a_student(setup: Setup, groups: dict[int, Group]) -> None:
    linh = student(groups[3], "Linh")

    assert post(setup, f"/groups/{groups[3].id}/students/{linh}/remove")[0] == 303

    assert now(setup)["Group 3"] == ["An"]


def test_keep_students_in_a_marked_group(setup: Setup, groups: dict[int, Group]) -> None:
    setup.world.mark(groups[3], setup.duc, "1")
    linh = student(groups[3], "Linh")
    before = now(setup)

    removed = post(setup, f"/groups/{groups[3].id}/students/{linh}/remove")
    moved = post(setup, f"/groups/{groups[3].id}/students/{linh}/move", into=groups[4].id)
    moved_in = post(
        setup,
        f"/groups/{groups[4].id}/students/{student(groups[4], 'Binh')}/move",
        into=groups[3].id,
    )

    assert [removed[0], moved[0], moved_in[0]] == [400, 400, 400]
    assert now(setup) == before


# --- US-02: a different limit for one group ---


def test_give_one_group_a_different_limit(setup: Setup, groups: dict[int, Group]) -> None:
    status, _ = post(setup, f"/groups/{groups[4].id}/edit", name="Group 4", presentation="7", qa="")

    assert status == 303
    with setup.world.uow() as uow:
        limits = [
            (g.presentation_seconds, g.qa_seconds) for g in uow.groups.groups_of(setup.session.id)
        ]
    assert limits == [(None, None), (420, None), (None, None), (None, None)]
    assert "7:00 + 3:00" in setup.as_("mai").get(f"/sessions/{setup.session.id}/groups").text

    post(setup, f"/groups/{groups[4].id}/edit", name="Group 4", presentation="", qa="0")
    with setup.world.uow() as uow:
        group = uow.groups.group(groups[4].id)
        assert group is not None
        assert (group.presentation_seconds, group.qa_seconds) == (None, 0)


# --- Mistakes ---


@pytest.mark.parametrize(
    ("data", "problem"),
    [
        ({"name": ""}, "Enter a student"),
        ({"name": "Khoa", "school_id": "x" * 101}, "too long"),
        ({"name": "giang"}, "Giang is already in Group 12"),
        ({"name": "Giang", "school_id": "V9"}, "Giang is already in Group 12"),
    ],
)
def test_problems_when_adding_a_student(
    setup: Setup, groups: dict[int, Group], data: dict[str, str], problem: str
) -> None:
    status, text = post(setup, f"/groups/{groups[3].id}/students", **data)

    assert (status, problem in text) == (400, True)


def test_ids_decide_whether_two_students_are_the_same(
    setup: Setup, groups: dict[int, Group]
) -> None:
    address = f"/groups/{groups[3].id}/students"
    assert post(setup, address, name="Khoa", school_id="V1")[0] == 303
    assert post(setup, address, name="Khoa", school_id="V2")[0] == 303
    assert post(setup, address, name="Somebody else", school_id="V1")[0] == 400


@pytest.mark.parametrize(("wanted", "place"), [(-5, 0), (99, 3), (3, 2)])
def test_positions_outside_the_list(
    setup: Setup, groups: dict[int, Group], wanted: int, place: int
) -> None:
    post(setup, f"/groups/{groups[4].id}/position", position=wanted)

    assert list(now(setup))[place] == "Group 4"


def test_a_group_cannot_be_merged_into_itself(setup: Setup, groups: dict[int, Group]) -> None:
    status, _ = post(setup, f"/groups/{groups[3].id}/merge", into=groups[3].id)

    assert status == 400
    assert now(setup)["Group 3"] == ["Linh", "An"]


def test_ids_that_do_not_belong_together(setup: Setup, groups: dict[int, Group]) -> None:
    """Mai's own group combined with someone else's group or student."""
    foreign = setup.world.group(setup.other_session, 1, "Hoa")
    before = now(setup)
    mine, linh = groups[3].id, student(groups[3], "Linh")

    assert post(setup, f"/groups/{mine}/merge", into=foreign.id)[0] == 404
    assert post(setup, f"/groups/{mine}/students/{linh}/move", into=foreign.id)[0] == 404
    assert post(setup, f"/groups/{mine}/students/{foreign.students[0].id}/remove")[0] == 404
    assert post(setup, f"/groups/{uuid4()}/position", position=1)[0] == 404
    assert now(setup) == before


# --- Permissions ---


def test_who_may_correct_groups(setup: Setup, groups: dict[int, Group]) -> None:
    group, linh = f"/groups/{groups[3].id}", student(groups[3], "Linh")
    into = {"into": groups[4].id}
    changes: list[tuple[str, dict[str, object]]] = [
        (f"{group}/edit", {"name": "New"}),
        (f"{group}/position", {"position": 2}),
        (f"{group}/students", {"name": "New"}),
        (f"{group}/students/{linh}/move", into),
        (f"{group}/students/{linh}/remove", {}),
        (f"{group}/merge", into),
    ]
    before = now(setup)

    for address, data in changes:
        statuses = [post(setup, address, who, **data)[0] for who in ("nobody", "vy", "ha", "duc")]
        assert statuses == [401, 404, 404, 403], address
    assert now(setup) == before


def test_who_may_open_the_group_pages(setup: Setup, groups: dict[int, Group]) -> None:
    for address in (f"/sessions/{setup.session.id}/groups", f"/groups/{groups[3].id}/edit"):
        people = ("nobody", "vy", "ha", "duc", "mai")
        statuses = [setup.as_(who).get(address).status_code for who in people]
        assert statuses == [303, 404, 404, 403, 200], address


def test_two_changes_at_once_wait_for_each_other(setup: Setup, groups: dict[int, Group]) -> None:
    """Group 12 disappears in a merge while someone else is moving it."""
    with setup.world.uow() as uow:
        uow.courses.lock_session(setup.session.id)
        moving = InBackground(lambda: post(setup, f"/groups/{groups[12].id}/position", position=1))
        assert moving.is_waiting()
        rules.merge_groups(uow, setup.mai, groups[12].id, groups[11].id)

    assert moving.result()[0] == 404
    assert now(setup)["Group 11"] == ["Chi", "Dung", "Giang"]
