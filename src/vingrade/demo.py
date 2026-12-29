"""Invented data for trying the app and for the demo. No real person is in here (NFR-3)."""

import random
import secrets
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from vingrade.grading import accounts, courses, groups, marking, results, rubrics
from vingrade.grading.errors import RuleError
from vingrade.grading.models import CriterionInput, LevelInput, User
from vingrade.grading.ports import PasswordHasher, UnitOfWork

FAMILY = "Tran Le Pham Hoang Vu Vo Dang Bui Do Ho Ngo Duong Ly".split()
GIVEN = "An Binh Chi Dung Giang Ha Hung Khoa Lam Linh Mai Minh Nga Oanh Phuc Quan Son Thao".split()
PEOPLE = {"mai": "Mai Demo", "duc": "Duc Demo", "lan": "Lan Demo", "khoa": "Khoa Demo"}
GROUPS, FINALISED, WITHOUT_ANY_MARK = 32, 6, 4

# Each criterion: its name, then the levels from low to high.
RUBRIC = [
    ("Content", ["Mostly wrong or missing", "Partly correct", "Correct, few gaps", "Complete"]),
    ("Slides", ["Hard to read", "Readable", "Clear and well designed"]),
    ("Delivery", ["Read from the slides", "Some eye contact", "Clear", "Clear and engaging"]),
    ("Q&A", ["Could not answer", "Some answers", "Good answers"]),
]
# Short notes for a low and a high score, as graders write them during a talk.
NOTES = {
    "Content": (
        ["main claim not proven", "2nd example wrong"],
        ["proof very clear", "good example"],
    ),
    "Slides": (["text too small", "slide 4 overloaded"], ["nice figures", "clean slides"]),
    "Delivery": (["too fast at the end", "read from notes"], ["good pace", "all members spoke"]),
    "Q&A": (["didn't get the question"], ["honest answers", "handled hard question well"]),
}
FINAL_COMMENT = (
    "Your main idea was easy to follow. Practise the end of the talk, and keep the text on the "
    "slides short."
)


def group_file(rng: random.Random) -> str:
    """97 students in 32 groups, in the form of a file from Canvas."""
    names = [f"{given} {family}" for family in FAMILY for given in GIVEN]
    rng.shuffle(names)
    rows = ["name,canvas_user_id,user_id,group_name"]
    for number in range(97):
        group = min(number // 3, GROUPS - 1) + 1
        rows.append(f"{names[number]},{9000 + number},DEMO{number:03},Team {group}")
    return "\n".join(rows)


def rubric() -> list[CriterionInput]:
    return [
        CriterionInput(
            name,
            str(len(levels) - 1),
            [LevelInput(str(points), text) for points, text in enumerate(levels)],
        )
        for name, levels in RUBRIC
    ]


def random_mark(
    uow: UnitOfWork, session_id: UUID, rng: random.Random, strictness: float
) -> marking.MarkInput:
    given = marking.MarkInput()
    for criterion in uow.rubrics.criteria(session_id):
        top = int(criterion.max_points)
        points = max(0, min(top, round(rng.gauss(top * 0.72 - strictness, 0.6))))
        given.points[criterion.id] = Decimal(points)
        if rng.random() < 0.6:
            given.comments[criterion.id] = rng.choice(NOTES[criterion.name][points * 2 > top])
    return given


def activate(uow: UnitOfWork, hasher: PasswordHasher, link: accounts.NewLink, now: datetime) -> str:
    password = secrets.token_urlsafe(9)
    accounts.set_password(uow, hasher, link.token, password, now)
    return password


def create_demo(uow: UnitOfWork, hasher: PasswordHasher, now: datetime) -> dict[str, str]:
    """A session in the middle of grading. Returns the passwords, which are new every time."""
    addresses = {short: f"{short}.demo@example.com" for short in PEOPLE}
    if any(uow.accounts.user_by_email(address) for address in addresses.values()):
        raise RuleError("The demo data is already there.")
    rng = random.Random(7)  # noqa: S311 (the same invented data every time, not a secret)

    link = accounts.create_instructor(uow, addresses["mai"], PEOPLE["mai"], now)
    mai = link.user
    passwords = {mai.email: activate(uow, hasher, link, now)}
    course = courses.create_course(uow, mai, "Demo course")
    session = courses.create_session(uow, mai, course.id, "Demo presentations", "5", "3")
    rubrics.save_rubric(uow, mai, session.id, rubric())
    groups.import_groups(uow, mai, session.id, group_file(rng))
    graders: list[User] = []
    for short in ("duc", "lan", "khoa"):
        new = courses.add_grader(uow, mai, session.id, addresses[short], PEOPLE[short], now)
        if new:
            passwords[new.user.email] = activate(uow, hasher, new, now)
            graders.append(new.user)

    listed = uow.groups.groups_of(session.id)
    for place, group in enumerate(listed[: GROUPS - WITHOUT_ANY_MARK]):
        for number, grader in enumerate(graders):
            if number == 2 and place >= 20:
                continue  # Khoa still has groups to mark
            given = random_mark(uow, session.id, rng, strictness=number * 0.25)
            given.grader_id = grader.id
            marking.save_mark(uow, grader, group.id, given, now, submit=True)
        if place < FINALISED:
            final = results.FinaliseInput(comment=FINAL_COMMENT)
            results.finalise(uow, mai, group.id, final, now)
    return passwords
