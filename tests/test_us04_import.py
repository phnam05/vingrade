"""US-04: import groups from a CSV file. All names are invented."""

import re
from html import unescape

import pytest

from conftest import Setup
from vingrade.grading.group_import import MAX_BYTES, MAX_ROWS, decode, read_groups
from vingrade.grading.models import Group

SIMPLE = "group,name\n3,Linh Tran\n3,An Le\n1,Binh Vo\n"
CANVAS_HEADING = (
    "name,canvas_user_id,user_id,login_id,sections,group_name,canvas_group_id,group_id\n"
)


def big_file() -> str:
    """97 students in 32 groups: 31 groups of three and one of four."""
    rows = [f"{min(i // 3 + 1, 32)},Student {i:02}" for i in range(97)]
    return "group,name\n" + "\n".join(rows) + "\n"


def preview(setup: Setup, data: bytes, who: str = "mai") -> tuple[int, str]:
    answer = setup.as_(who).post(
        f"/sessions/{setup.session.id}/groups/preview",
        files={"file": ("groups.csv", data, "text/csv")},
    )
    return answer.status_code, answer.text


def confirm(setup: Setup, preview_page: str) -> int:
    """Send back the text that the preview contains, as the browser does."""
    found = re.search(r'<textarea name="text" hidden>\n(.*?)</textarea>', preview_page, re.S)
    assert found
    text = unescape(found[1]).replace("\n", "\r\n")
    address = f"/sessions/{setup.session.id}/groups/import"
    return setup.as_("mai").post(address, data={"text": text}).status_code


def saved(setup: Setup) -> list[Group]:
    with setup.world.uow() as uow:
        return list(uow.groups.groups_of(setup.session.id))


# --- The scenarios of US-04 ---


def test_import_a_valid_file(setup: Setup) -> None:
    status, text = preview(setup, big_file().encode())
    assert status == 200
    assert "32 groups with 97 students" in text
    assert saved(setup) == []  # only a preview

    assert confirm(setup, text) == 303

    groups = saved(setup)
    assert len(groups) == 32
    assert sum(len(group.students) for group in groups) == 97
    grading_list = setup.as_("duc").get(f"/sessions/{setup.session.id}").text
    places = [grading_list.index(f"<td>Group {n}</td>") for n in range(1, 33)]
    assert places == sorted(places)


def test_import_a_group_file_from_canvas(setup: Setup) -> None:
    data = CANVAS_HEADING + (
        '"Trần, Linh",101,V001,linh,"Section 1, Section 2",Team Newton,7,\n'
        "An Le,102,V002,an,Section 1,Team Curie,8,\n"
        "Binh Vo,103,V003,binh,Section 1,Team Newton,7,\n"
        "Chi Do,104,V004,chi,Section 1,,,\n"
    )

    status, text = preview(setup, data.encode())
    assert status == 200
    assert "they are in no group: Chi Do" in text
    assert confirm(setup, text) == 303

    newton, curie = saved(setup)
    assert (newton.name, curie.name) == ("Team Newton", "Team Curie")
    assert [(s.name, s.canvas_id, s.school_id) for s in newton.students] == [
        ("Trần, Linh", "101", "V001"),
        ("Binh Vo", "103", "V003"),
    ]


def test_reject_a_file_with_errors(setup: Setup) -> None:
    rows = big_file().splitlines()
    rows[11] = ",Student 10"  # row 12 has no group
    rows[19] = rows[4]  # row 20 repeats the student of row 5
    data = "\n".join(rows)

    status, text = preview(setup, data.encode())

    assert status == 400
    assert "Row 12: the group is missing." in text
    assert "Row 20: Student 03 is already in row 5." in text
    # Sending the file directly, without the preview, saves nothing either.
    address = f"/sessions/{setup.session.id}/groups/import"
    assert setup.as_("mai").post(address, data={"text": data}).status_code == 400
    assert saved(setup) == []


# --- Reading files ---


def names(text: str) -> dict[str, list[str]]:
    result = read_groups(text)
    assert result.problems == []
    return {group.name: [student.name for student in group.students] for group in result.groups}


def test_groups_keep_the_order_of_the_file() -> None:
    assert list(names(SIMPLE)) == ["Group 3", "Group 1"]


@pytest.mark.parametrize(
    "data",
    [
        SIMPLE.encode(),
        SIMPLE.encode("utf-8-sig"),
        SIMPLE.encode("utf-16"),
        SIMPLE.replace(",", ";").encode(),
        SIMPLE.replace(",", "\t").encode(),
        SIMPLE.replace("\n", "\r\n").encode(),
        SIMPLE.replace("group,name", " Group , Student Name ").encode(),
        (SIMPLE + "\n,,\n").encode(),
    ],
)
def test_files_from_different_programs(data: bytes) -> None:
    assert names(decode(data)) == {"Group 3": ["Linh Tran", "An Le"], "Group 1": ["Binh Vo"]}


def test_accents_and_commas_in_names() -> None:
    assert names('group,name\nĐội 1,"Nguyễn, Ánh"\n') == {"Đội 1": ["Nguyễn, Ánh"]}


def test_a_group_name_in_different_capitals_is_the_same_group() -> None:
    assert names("group,name\nTeam A,An\nteam a,Binh\n") == {"Team A": ["An", "Binh"]}


def test_two_people_with_the_same_name_need_an_id() -> None:
    with_ids = "group,name,student_id\n1,An Le,V1\n2,An Le,V2\n"
    assert names(with_ids) == {"Group 1": ["An Le"], "Group 2": ["An Le"]}

    assert read_groups("group,name\n1,An Le\n2,an le\n").problems == [
        "Row 3: an le is already in row 2."
    ]


def test_the_same_id_twice_is_the_same_person() -> None:
    text = "group,name,student_id\n1,An Le,V1\n2,An Van Le,V1\n"

    assert read_groups(text).problems == ["Row 3: An Van Le is already in row 2."]


@pytest.mark.parametrize(
    ("text", "problem"),
    [
        ("", "The file is empty."),
        ("\n,,\n", "The file is empty."),
        ("name\nAn\n", 'needs a column called "group"'),
        ("group\n1\n", 'needs a column called "name"'),
        ("group,name\n1,\n", "Row 2: the student's name is missing."),
        ("group,name\n", "no student with a group"),
        ("group,name\n1," + "x" * 200, "Row 2: a value is too long."),
        ("group,name\n" + "1,An\n" * MAX_ROWS, "more than 2000 rows"),
        ('group,name\n1,"' + "x" * 200_000 + '"', "cannot be read"),
        (CANVAS_HEADING + "An,1,2,3,4,,,\n", "no student with a group"),
    ],
)
def test_problems_in_a_file(text: str, problem: str) -> None:
    result = read_groups(text)

    assert any(problem in one for one in result.problems), result.problems


def test_a_file_in_another_encoding_is_explained(setup: Setup) -> None:
    status, text = preview(setup, "group,name\n1,Café\n".encode("cp1252"))

    assert status == 400
    assert "not saved as UTF-8" in text


def test_a_file_that_is_too_large(setup: Setup) -> None:
    assert "too large" in preview(setup, b"x" * (MAX_BYTES + 1))[1]


def test_names_cannot_add_html_to_the_page(setup: Setup) -> None:
    _, text = preview(setup, b"group,name\n1,</textarea><script>alert(1)</script>\n")

    assert "<script>alert" not in text


# --- Importing again ---


def test_a_new_file_replaces_the_groups_before_grading(setup: Setup) -> None:
    confirm(setup, preview(setup, big_file().encode())[1])

    _, text = preview(setup, SIMPLE.encode())

    assert "This replaces the 32 groups" in text
    assert confirm(setup, text) == 303
    assert [group.name for group in saved(setup)] == ["Group 3", "Group 1"]


def test_a_new_file_is_refused_once_grading_starts(setup: Setup) -> None:
    setup.world.rubric(setup.session, 2)
    group = setup.world.group(setup.session, 7, "Linh")
    setup.world.mark(group, setup.duc, draft=True)

    answer = setup.as_("mai").post(
        f"/sessions/{setup.session.id}/groups/import", data={"text": SIMPLE}
    )

    assert answer.status_code == 400
    assert "Grading has started" in answer.text
    assert [group.name for group in saved(setup)] == ["Group 7"]


# --- Permissions ---


def test_who_may_import(setup: Setup) -> None:
    people = ("nobody", "vy", "ha", "duc", "mai")
    address = f"/sessions/{setup.session.id}/groups/import"

    assert [preview(setup, SIMPLE.encode(), who)[0] for who in people] == [401, 404, 404, 403, 200]
    assert [setup.as_(w).post(address, data={"text": SIMPLE}).status_code for w in people] == [
        401,
        404,
        404,
        403,
        303,
    ]
