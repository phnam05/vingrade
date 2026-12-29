"""US-10: feedback sheets. US-12: exporting results, also for Canvas."""

import csv
import io
import re
import zipfile

import pytest
from fastapi.testclient import TestClient
from httpx2 import Response

from conftest import InBackground, Setup
from vingrade.grading.canvas_export import same_name
from vingrade.grading.models import Group, Student

HEADINGS = "Student,ID,SIS User ID,SIS Login ID,Section,Talk (1234),Essay (77),Final Score\n"
POSSIBLE = "    Points Possible,,,,,10.00,20.00,(read only)\n"


def add_group(setup: Setup, number: int, *students: Student | str) -> Group:
    group = setup.world.group(setup.session, number)
    with setup.world.uow() as uow:
        saved = uow.groups.group(group.id)
        assert saved is not None
        for position, one in enumerate(students, start=1):
            student = Student(one, position) if isinstance(one, str) else one
            student.position = position
            saved.students.append(student)
        uow.commit()
    return group


def finalise(setup: Setup, group: Group, comment: str = "Clear talk.", **more: str) -> None:
    fields = {"basis": "average", "comment": comment, "confirmed": "yes"} | more
    answer = setup.as_("mai").post(f"/groups/{group.id}/finalise", data=fields)
    assert answer.status_code == 303, answer.text


@pytest.fixture
def group(setup: Setup) -> Group:
    """Group 7 is finalised with 7.5. Its three students have a Canvas ID, a school ID and none."""
    setup.world.rubric(setup.session, 5, 5)
    group = add_group(
        setup,
        7,
        Student("Linh Đỗ", 1, canvas_id="1001"),
        Student("An Bùi", 2, school_id="S2"),
        "Hà Thị Lê",
    )
    setup.world.mark(group, setup.duc, "4", "4", comment="Duc's private words")
    setup.world.mark(group, setup.lan, "3.5", "3.5")
    finalise(setup, group)
    return group


@pytest.fixture
def unfinished(setup: Setup, group: Group) -> Group:
    nine = add_group(setup, 9, "Khoa Trần")
    setup.world.mark(nine, setup.duc, "2", "2")
    return nine


def rows(answer: Response) -> list[list[str]]:
    assert answer.status_code == 200, answer.text
    return list(csv.reader(io.StringIO(answer.content.decode("utf-8-sig"), newline="")))


def upload(client: TestClient, setup: Setup, text: str | bytes) -> Response:
    data = text.encode() if isinstance(text, str) else text
    return client.post(f"/sessions/{setup.session.id}/canvas", files={"file": ("g.csv", data)})


def canvas_file(
    setup: Setup, text: str, assignment: str = "Talk (1234)", who: str = "mai"
) -> Response:
    return setup.as_(who).post(
        f"/sessions/{setup.session.id}/canvas/file", data={"text": text, "assignment": assignment}
    )


# --- US-10: feedback sheets ---


def test_download_a_sheet(setup: Setup, group: Group) -> None:
    answer = setup.as_("mai").get(f"/groups/{group.id}/sheet")

    assert answer.status_code == 200
    assert "Group%207%20feedback.html" in answer.headers["content-disposition"]
    assert "Final mark: 7.5 / 10" in answer.text
    assert answer.text.count("3.75 / 5") == 2
    assert "Clear talk." in answer.text and "Linh Đỗ" in answer.text
    for secret in ("Duc", "Lan", "private words", "3.5 ", "rounding"):
        assert secret not in answer.text


def test_explain_a_rounding_difference(setup: Setup) -> None:
    setup.world.rubric(setup.session, 5, 5)
    group = add_group(setup, 7, "Linh")
    khoa = setup.world.person("Khoa")
    # Averages 2.333... and 2.333... are shown as 2.33 each. Their sum, 4.666..., is 4.67.
    setup.world.mark(group, setup.duc, "2", "2")
    setup.world.mark(group, setup.lan, "2.5", "2.5")
    setup.world.mark(group, khoa, "2.5", "2.5")
    finalise(setup, group)

    sheet = setup.as_("mai").get(f"/groups/{group.id}/sheet").text

    assert sheet.count("2.33 / 5") == 2
    assert "Final mark: 4.67 / 10" in sheet
    assert "because of rounding" in sheet


def test_leave_out_unfinished_groups(setup: Setup) -> None:
    setup.world.rubric(setup.session, 5)
    for number in range(1, 33):
        group = add_group(setup, number, f"Student {number}")
        setup.world.mark(group, setup.duc, "4")
        if number <= 30:
            finalise(setup, group)
    mai = setup.as_("mai")

    answer = mai.get(f"/sessions/{setup.session.id}/sheets")

    archive = zipfile.ZipFile(io.BytesIO(answer.content))
    names = archive.namelist()
    assert len([name for name in names if name.endswith(".html")]) == 30
    assert names[0] == "001 Group 1.html"
    assert "Student 30" in archive.read("030 Group 30.html").decode()
    note = archive.read("Not ready.txt").decode().splitlines()
    assert note[1:] == ["Group 31", "Group 32"]
    page = mai.get(f"/sessions/{setup.session.id}/results").text
    assert "30 of 32 groups are finalised." in page
    assert page.count("Group 3") == 2


def test_no_note_when_every_group_is_ready(setup: Setup, group: Group) -> None:
    answer = setup.as_("mai").get(f"/sessions/{setup.session.id}/sheets")

    assert zipfile.ZipFile(io.BytesIO(answer.content)).namelist() == ["007 Group 7.html"]


def test_no_sheet_before_finalising(setup: Setup, unfinished: Group) -> None:
    mai = setup.as_("mai")
    assert mai.get(f"/groups/{unfinished.id}/sheet").status_code == 400
    mai.post(f"/groups/{unfinished.id}/finalise", data={"comment": "x", "confirmed": "yes"})
    mai.post(f"/groups/{unfinished.id}/reopen", data={"reason": "x"})
    assert mai.get(f"/groups/{unfinished.id}/sheet").status_code == 400


def test_no_sheets_at_all(setup: Setup) -> None:
    answer = setup.as_("mai").get(f"/sessions/{setup.session.id}/sheets")
    assert answer.status_code == 400
    assert "No group is finalised yet." in answer.text


def test_text_in_a_sheet_is_not_code(setup: Setup) -> None:
    setup.world.rubric(setup.session, 5)
    group = add_group(setup, 1, "Linh <b>")
    setup.world.mark(group, setup.duc, "4")
    finalise(setup, group, "<script>alert(1)</script>\nSecond line")

    sheet = setup.as_("mai").get(f"/groups/{group.id}/sheet").text

    assert "<script>" not in sheet and "Linh <b>" not in sheet
    assert "&lt;script&gt;" in sheet


# --- US-12: the list of marks ---


def test_export_finalised_marks(setup: Setup, unfinished: Group) -> None:
    answer = setup.as_("mai").get(f"/sessions/{setup.session.id}/results.csv")

    assert answer.content.startswith(b"\xef\xbb\xbf")  # so that Excel shows Vietnamese names
    assert rows(answer) == [
        ["Group", "Student", "Student ID", "Mark (out of 10)"],
        ["Group 7", "Linh Đỗ", "", "7.5"],
        ["Group 7", "An Bùi", "S2", "7.5"],
        ["Group 7", "Hà Thị Lê", "", "7.5"],
        ["Group 9", "Khoa Trần", "", ""],
    ]


@pytest.mark.parametrize("name", ["=1+1", "+1", "-1", "@SUM(A1)"])
def test_a_name_is_never_a_formula(setup: Setup, name: str) -> None:
    add_group(setup, 1, name)

    listed = rows(setup.as_("mai").get(f"/sessions/{setup.session.id}/results.csv"))

    assert listed[1][1] == f"'{name}"


# --- US-12: the file for Canvas ---

GRADEBOOK = (
    HEADINGS
    + POSSIBLE
    + '"Do, Linh",1001,X1,linh,Section 1,3,18,90\n'
    + '"Another name, An",1002,S2,an,Section 1,,17,85\n'
    + '"Lê, Hà Thị",1003,X3,ha,"Section 1, Section 2",,16,80\n'
    + '"Trần, Khoa",1004,X4,khoa,Section 1,,15,75\n'
    + '"Stranger, Sam",1005,X5,sam,Section 1,,14,70\n'
    + '"Student, Test",1006,,test,Section 1,,,\n'
)


def test_export_marks_for_canvas(setup: Setup, unfinished: Group) -> None:
    listed = rows(canvas_file(setup, GRADEBOOK))

    assert listed == [
        ["Student", "ID", "SIS User ID", "SIS Login ID", "Section", "Talk (1234)"],
        ["    Points Possible", "", "", "", "", "10.00"],
        ["Do, Linh", "1001", "X1", "linh", "Section 1", "7.5"],
        ["Another name, An", "1002", "S2", "an", "Section 1", "7.5"],
        ["Lê, Hà Thị", "1003", "X3", "ha", "Section 1, Section 2", "7.5"],
        ["Trần, Khoa", "1004", "X4", "khoa", "Section 1", ""],
        ["Stranger, Sam", "1005", "X5", "sam", "Section 1", ""],
    ]


def test_report_students_who_cannot_be_matched(setup: Setup, unfinished: Group) -> None:
    page = upload(setup.as_("mai"), setup, GRADEBOOK)

    assert page.status_code == 200
    assert "3 of 5 students in the file get a mark." in page.text
    assert re.search(r"Not matched.*</b> Stranger, Sam</p>", page.text)
    assert re.search(r"not finalised.*</b> Trần, Khoa</p>", page.text)
    assert "are not in this file" not in page.text
    # The text in the page is the file, ready for the next step.
    assert "Do, Linh" in page.text
    assert "Essay (77) (worth 20.00 points in Canvas, but 10 here)" in page.text
    assert "Talk (1234)</option>" in page.text


def test_report_a_mark_that_does_not_reach_canvas(setup: Setup, group: Group) -> None:
    page = upload(setup.as_("mai"), setup, HEADINGS + "Linh Do,1001,,,,,,\n").text

    assert re.search(r"are not in this file:</b> An Bùi; Hà Thị Lê</p>", page)
    assert "worth" not in page


def test_the_same_name_twice_is_not_guessed(setup: Setup) -> None:
    setup.world.rubric(setup.session, 5)
    one, two = add_group(setup, 1, "Ha Le", "Vy Ho"), add_group(setup, 2, "Hà Lê")
    for group in (one, two):
        setup.world.mark(group, setup.duc, "4")
        finalise(setup, group)
    text = HEADINGS + "Ha Le,1,,,,,,\nVy Ho,2,,,,,,\n"

    assert [row[-1] for row in rows(canvas_file(setup, text))[1:]] == ["", "4"]
    # Two people with the same name in Canvas are not guessed either.
    text += '"Ho, Vy",3,,,,,,\n'
    assert [row[-1] for row in rows(canvas_file(setup, text))[1:]] == ["", "", ""]


@pytest.mark.parametrize("ids", ["2002,", "1001,S9"])
def test_the_same_name_with_another_id_is_another_person(setup: Setup, ids: str) -> None:
    setup.world.rubric(setup.session, 5)
    group = add_group(setup, 1, Student("Linh Do", 1, canvas_id="1001", school_id="S1"))
    setup.world.mark(group, setup.duc, "4")
    finalise(setup, group)

    listed = rows(canvas_file(setup, HEADINGS + f"Linh Do,{ids},,,,,\n"))

    assert listed[1][-1] == ""


def test_semicolons_and_short_rows(setup: Setup, group: Group) -> None:
    text = "Student;ID;Talk (1234)\nManual Posting\nLinh;1001\n"

    answer = canvas_file(setup, text)

    assert answer.text == "Student;ID;Talk (1234)\r\nLinh;1001;7.5\r\n"


@pytest.mark.parametrize(
    ("text", "problem"),
    [
        ("", "not a gradebook from Canvas"),
        ("name,group\nLinh,1\n", "not a gradebook from Canvas"),
        ("Student,ID,Final Score\nLinh,1001,8\n", "no assignment"),
        (HEADINGS + POSSIBLE, "no students"),
        (HEADINGS + "x" * 140_000 + ",1\n", "cannot be read"),
        (b"Student,ID\n\xff", "not saved as UTF-8"),
        (b"x" * 2_000_001, "too large"),
    ],
)
def test_files_that_are_not_a_gradebook(
    setup: Setup, group: Group, text: str | bytes, problem: str
) -> None:
    page = upload(setup.as_("mai"), setup, text)

    assert (page.status_code, problem in page.text) == (400, True)


def test_points_that_are_not_a_number(setup: Setup, group: Group) -> None:
    page = upload(setup.as_("mai"), setup, GRADEBOOK.replace("10.00", "(read only)"))

    assert page.status_code == 200
    assert "Talk (1234)</option>" in page.text


def test_an_assignment_that_is_not_in_the_file(setup: Setup, group: Group) -> None:
    for name in ("", "Final Score", "Other (5)"):
        assert canvas_file(setup, GRADEBOOK, name).status_code == 400


@pytest.mark.parametrize(
    ("one", "other", "same"),
    [
        ("Lê, Hà Thị", "Ha Thi LE", True),
        ("Đỗ An", "an do", True),
        ("Lê Hà", "Hà Lê", True),
        ("Ha Le", "Ha Li", False),
        ("Lê Hà", "Lê Hạ", False),  # different accents are different names
    ],
)
def test_comparing_names(one: str, other: str, same: bool) -> None:
    assert same_name(one, other) is same
    assert same_name(other, one) is same


def test_another_accent_is_another_person(setup: Setup) -> None:
    setup.world.rubric(setup.session, 5)
    group = add_group(setup, 1, "Lê Hạ")
    setup.world.mark(group, setup.duc, "4")
    finalise(setup, group)

    assert rows(canvas_file(setup, HEADINGS + "Lê Hà,1,,,,,,\n"))[1][-1] == ""
    assert rows(canvas_file(setup, HEADINGS + "Le Ha,1,,,,,,\n"))[1][-1] == "4"


def test_one_student_cannot_fill_two_rows(setup: Setup) -> None:
    setup.world.rubric(setup.session, 5)
    group = add_group(setup, 1, Student("An Nguyen", 1, school_id="S1"))
    setup.world.mark(group, setup.duc, "4")
    finalise(setup, group)
    text = HEADINGS + '"Nguyen, An Binh",11,S1,,,,,\n"Nguyen, An",12,,,,,,\n'

    page = upload(setup.as_("mai"), setup, text).text

    assert "0 of 2 students in the file get a mark." in page
    assert "Nguyen, An Binh; Nguyen, An</p>" in page


def test_matches_by_name_only_are_shown(setup: Setup, group: Group) -> None:
    page = upload(setup.as_("mai"), setup, GRADEBOOK).text

    assert re.search(r"Matched by name only.*</b> Lê, Hà Thị = Hà Thị Lê, Group 7</p>", page)


def test_a_download_waits_for_a_change(setup: Setup, group: Group) -> None:
    """Otherwise it could combine old marks with a new result."""
    with setup.world.uow() as uow:
        uow.courses.lock_session(setup.session.id, shared=True)  # as saving and finalising do
        download = InBackground(
            lambda: setup.as_("mai").get(f"/sessions/{setup.session.id}/results.csv").status_code
        )
        assert download.is_waiting()
        uow.commit()
    assert download.result() == 200


def test_a_name_cannot_be_split_into_two_cells(setup: Setup) -> None:
    add_group(setup, 1, "Linh;=1+1")
    answer = setup.as_("mai").get(f"/sessions/{setup.session.id}/results.csv")
    assert '"Linh;=1+1"' in answer.text


# --- Permissions ---


def test_only_instructors_of_the_course(setup: Setup, group: Group) -> None:
    session = f"/sessions/{setup.session.id}"
    addresses = [f"/groups/{group.id}/sheet"]
    addresses += [f"{session}/{name}" for name in ("results", "results.csv", "sheets")]
    expected = {"nobody": 303, "vy": 404, "ha": 404, "duc": 403, "mai": 200}

    for who, status in expected.items():
        client = setup.as_(who)
        assert [client.get(address).status_code for address in addresses] == [status] * 4, who
        changed = 401 if who == "nobody" else status
        assert upload(client, setup, GRADEBOOK).status_code == changed
        assert canvas_file(setup, GRADEBOOK, who=who).status_code == changed
