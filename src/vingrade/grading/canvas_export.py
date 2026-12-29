"""Putting final marks in a gradebook file exported from Canvas (US-12).

The file is read, filled in and given back. It is never stored, because it can hold marks for
other assignments.
"""

import csv
import re
import unicodedata
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation

from vingrade.grading.errors import RuleError
from vingrade.grading.exports import SessionResults, to_csv
from vingrade.grading.group_import import raw_rows
from vingrade.grading.models import Student
from vingrade.grading.rubrics import format_points

# The columns that Canvas uses to recognise a student. They are given back unchanged.
STUDENT_COLUMNS = (
    "Student",
    "ID",
    "SIS User ID",
    "SIS Login ID",
    "Integration ID",
    "Root Account",
    "Section",
)
MAX_GRADEBOOK_BYTES = 2_000_000


@dataclass
class Gradebook:
    headings: list[str]
    separator: str
    students: list[list[str]] = field(default_factory=list)
    points_possible: list[str] | None = None

    @property
    def assignments(self) -> list[str]:
        """Canvas ends the name of each assignment with its number, such as "Talk (1234)"."""
        return [heading for heading in self.headings if re.search(r"\(\d+\)\s*$", heading)]

    def value(self, row: Sequence[str], column: str) -> str:
        if column not in self.headings:
            return ""
        place = self.headings.index(column)
        return row[place] if place < len(row) else ""


@dataclass
class CanvasPlan:
    """Which mark each student in the gradebook gets, and who could not be matched."""

    gradebook: Gradebook
    marks: list[str] = field(default_factory=list)
    unmatched: list[str] = field(default_factory=list)
    not_ready: list[str] = field(default_factory=list)
    by_name: list[str] = field(default_factory=list)  # matched without an ID, for checking
    missing: list[str] = field(default_factory=list)  # in a finalised group, not in the file

    @property
    def filled(self) -> int:
        return sum(1 for mark in self.marks if mark)


def read_gradebook(text: str) -> Gradebook:
    try:
        rows, separator = raw_rows(text)
    except csv.Error as error:
        raise RuleError("The file cannot be read as a CSV file.") from error
    headings = rows[0] if rows else []
    if "Student" not in headings or "ID" not in headings:
        raise RuleError(
            "This is not a gradebook from Canvas. In Canvas, open Grades and choose Export."
        )
    book = Gradebook(headings, separator)
    if not book.assignments:
        raise RuleError("The file has no assignment. Create the assignment in Canvas first.")
    for row in rows[1:]:
        name = book.value(row, "Student").strip()
        if re.fullmatch(r"\d+", book.value(row, "ID").strip()):
            # Canvas adds an invented student to try things out.
            if name.casefold() not in ("student, test", "test student"):
                book.students.append(row)
        elif name.casefold() == "points possible":
            book.points_possible = row
    if not book.students:
        raise RuleError("The file has no students.")
    return book


def words(name: str) -> str:
    """The words of a name in one order, so that "Le, Ha" is the same as "Ha Le"."""
    return " ".join(sorted(re.findall(r"\w+", unicodedata.normalize("NFC", name.casefold()))))


def name_key(name: str) -> str:
    """The same without accents, because accounts are often written without them."""
    plain = unicodedata.normalize("NFD", words(name).replace("đ", "d"))
    return words("".join(one for one in plain if not unicodedata.combining(one)))


def same_name(one: str, other: str) -> bool:
    """ "Lê Hà" is the same as "Ha Le", but not the same as "Lê Hạ"."""
    if name_key(one) != name_key(other):
        return False
    return words(one) == words(other) or name_key(one) in (words(one), words(other))


def contradicts(student: Student, canvas_id: str, school_id: str) -> bool:
    """The same name with another ID is another person."""
    return bool(
        (student.canvas_id and student.canvas_id != canvas_id)
        or (student.school_id and school_id and student.school_id != school_id)
    )


@dataclass(frozen=True)
class Match:
    student: Student
    by_name: bool


def match(gradebook: Gradebook, students: Sequence[Student]) -> list[Match | None]:
    """By ID first. By name only if nobody else in the course or the file has that name.

    A wrong match is worse than none, so a student who fits two rows gets no mark in either.
    """
    by_canvas = {one.canvas_id: one for one in students if one.canvas_id}
    by_school = {one.school_id: one for one in students if one.school_id}
    keys = Counter(name_key(one.name) for one in students)
    by_name = {key: one for one in students if keys[key := name_key(one.name)] == 1}
    in_file = Counter(name_key(gradebook.value(row, "Student")) for row in gradebook.students)

    found: list[Match | None] = []
    for row in gradebook.students:
        canvas_id = gradebook.value(row, "ID").strip()
        school_id = gradebook.value(row, "SIS User ID").strip()
        name = gradebook.value(row, "Student")
        student = by_canvas.get(canvas_id) or by_school.get(school_id)
        only_name = student is None
        if student is None and in_file[name_key(name)] == 1:
            student = by_name.get(name_key(name))
            if student is not None and not same_name(student.name, name):
                student = None
        if student is None or contradicts(student, canvas_id, school_id):
            found.append(None)
        else:
            found.append(Match(student, only_name))
    uses = Counter(one.student.id for one in found if one)
    return [one if one and uses[one.student.id] == 1 else None for one in found]


def plan_export(gradebook: Gradebook, results: SessionResults) -> CanvasPlan:
    group_of = {one.id: group for group in results.groups for one in group.students}
    students = [one for group in results.groups for one in group.students]
    plan, seen = CanvasPlan(gradebook), set()
    for row, found in zip(gradebook.students, match(gradebook, students), strict=True):
        mark = ""
        name = gradebook.value(row, "Student").strip()
        if found is None:
            plan.unmatched.append(name)
        else:
            student = found.student
            seen.add(student.id)
            if sheet := results.sheets.get(group_of[student.id].id):
                mark = format_points(sheet.mark)
            else:
                plan.not_ready.append(name)
            if found.by_name:
                plan.by_name.append(f"{name} = {student.name}, {group_of[student.id].name}")
        plan.marks.append(mark)
    plan.missing = [
        one.name for one in students if one.id not in seen and group_of[one.id].id in results.sheets
    ]
    return plan


def different_maximum(gradebook: Gradebook, assignment: str, maximum: Decimal) -> str | None:
    """The points of the assignment in Canvas, if they differ from the rubric's."""
    text = gradebook.value(gradebook.points_possible or [], assignment).strip()
    try:
        return text if text and Decimal(text) != maximum else None
    except InvalidOperation:
        return None  # Canvas writes "(read only)" in some columns


def canvas_csv(plan: CanvasPlan, assignment: str) -> str:
    """Only the student columns and one assignment, so nothing else can change in Canvas."""
    book = plan.gradebook
    if assignment not in book.assignments:
        raise RuleError("Choose an assignment from the file.")
    kept = [heading for heading in STUDENT_COLUMNS if heading in book.headings]
    rows = [[*kept, assignment]]
    if book.points_possible is not None:
        rows.append([book.value(book.points_possible, one) for one in [*kept, assignment]])
    rows += [
        [*(book.value(row, one) for one in kept), mark]
        for row, mark in zip(book.students, plan.marks, strict=True)
    ]
    return to_csv(rows, book.separator)
