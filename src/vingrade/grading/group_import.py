"""Reading a group list from a CSV file, including the one that Canvas exports (US-04).

Reading never saves anything. It returns the groups, or every problem in the file.
"""

import csv
import io
import re
from dataclasses import dataclass, field

from vingrade.grading.models import Student

MAX_BYTES, MAX_ROWS = 500_000, 2_000
# Names of columns, in small letters. The first ones are those of Canvas.
GROUP_COLUMNS = ("group_name", "group", "group_number")
NAME_COLUMNS = ("name", "student", "student_name", "full_name")
CANVAS_ID_COLUMNS = ("canvas_user_id",)
SCHOOL_ID_COLUMNS = ("user_id", "sis_user_id", "student_id")
ENCODING_PROBLEM = (
    'The file is not saved as UTF-8. In Excel, choose Save As and "CSV UTF-8 (Comma delimited)".'
)


@dataclass
class ImportedGroup:
    name: str
    students: list[Student] = field(default_factory=list)


@dataclass
class GroupFile:
    """The result of reading a file. It may only be used when there are no problems."""

    groups: list[ImportedGroup] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)
    without_group: list[str] = field(default_factory=list)

    @property
    def student_count(self) -> int:
        return sum(len(group.students) for group in self.groups)


def decode(data: bytes) -> str:
    """Read UTF-8 with or without Excel's marker, and UTF-16. Raises ValueError otherwise."""
    encoding = "utf-16" if data[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
    return data.decode(encoding)


def raw_rows(text: str) -> tuple[list[list[str]], str]:
    """The cells exactly as written, and the separator.

    Excel writes ";" or a tab instead of a comma in some countries. The heading tells which.
    """
    heading = text.lstrip("\ufeff").split("\n", 1)[0]
    separator = max(",;\t", key=heading.count)
    reader = csv.reader(io.StringIO(text.lstrip("\ufeff"), newline=""), delimiter=separator)
    return list(reader), separator


def read_rows(text: str) -> list[list[str]]:
    rows, _ = raw_rows(text)
    return [[" ".join(cell.split()) for cell in row] for row in rows]


def find_column(headings: list[str], names: tuple[str, ...]) -> int | None:
    for name in names:
        if name in headings:
            return headings.index(name)
    return None


def cell(row: list[str], column: int | None) -> str:
    return row[column] if column is not None and column < len(row) else ""


def group_title(text: str) -> str:
    """A file that only has numbers gets readable names."""
    return f"Group {text}" if re.fullmatch(r"[0-9]+", text) else text


def read_groups(text: str) -> GroupFile:
    result = GroupFile()
    try:
        rows = read_rows(text)
    except csv.Error:
        result.problems.append("The file cannot be read as a CSV file.")
        return result
    if not any(any(row) for row in rows):
        result.problems.append("The file is empty.")
        return result
    if len(rows) > MAX_ROWS:
        result.problems.append(f"The file has more than {MAX_ROWS} rows.")
        return result

    headings = [heading.lower().replace(" ", "_") for heading in rows[0]]
    group_column = find_column(headings, GROUP_COLUMNS)
    name_column = find_column(headings, NAME_COLUMNS)
    canvas_column = find_column(headings, CANVAS_ID_COLUMNS)
    school_column = find_column(headings, SCHOOL_ID_COLUMNS)
    if group_column is None:
        result.problems.append('The first row needs a column called "group" or "group_name".')
    if name_column is None:
        result.problems.append('The first row needs a column called "name" or "student".')
    if result.problems:
        return result

    groups: dict[str, ImportedGroup] = {}
    first_rows: dict[tuple[str, str], int] = {}
    for number, row in enumerate(rows[1:], start=2):
        if not any(row):
            continue
        group, name = cell(row, group_column), cell(row, name_column)
        canvas_id, school_id = cell(row, canvas_column), cell(row, school_column)
        if not name:
            result.problems.append(f"Row {number}: the student's name is missing.")
        if not group and canvas_column is None:
            result.problems.append(f"Row {number}: the group is missing.")
        if max(len(group), len(name)) > 190 or max(len(canvas_id), len(school_id)) > 100:
            result.problems.append(f"Row {number}: a value is too long.")
        # The same name twice is fine when IDs show that these are two people.
        keys = [("canvas", canvas_id)] if canvas_id else []
        keys += [("school", school_id)] if school_id else []
        keys = keys or ([("name", name.casefold())] if name else [])
        earlier = next((first_rows[key] for key in keys if key in first_rows), None)
        if earlier is not None:
            result.problems.append(f"Row {number}: {name} is already in row {earlier}.")
        for key in keys:
            first_rows.setdefault(key, number)
        if not group:
            # Canvas also lists students who are in no group. They are shown, not imported.
            result.without_group.append(name)
            continue
        entry = groups.setdefault(group.casefold(), ImportedGroup(group_title(group)))
        entry.students.append(
            Student(name, len(entry.students) + 1, canvas_id or None, school_id or None)
        )
    result.groups = list(groups.values())
    if not result.groups and not result.problems:
        result.problems.append("The file has no student with a group.")
    return result
