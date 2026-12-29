"""US-09: finalise and reopen a result. Also BR-6, BR-9 and the scenarios of BR-15 about it."""

import re
from decimal import Decimal

import pytest

from conftest import Clock, InBackground, Setup
from vingrade.grading.models import Action, Criterion, Group, HistoryEntry, Result, ResultState

COMMENT = "Clear talk. Practise the questions."


@pytest.fixture
def criteria(setup: Setup) -> list[Criterion]:
    return setup.world.rubric(setup.session, 5, 5)


@pytest.fixture
def group(setup: Setup, criteria: list[Criterion]) -> Group:
    """Group 7 with an average of 7.5: Duc gave 8 and Lan gave 7."""
    group = setup.world.group(setup.session, 7, "Linh", "An")
    setup.world.mark(group, setup.duc, "4", "4")
    setup.world.mark(group, setup.lan, "3.5", "3.5")
    return group


def finalise(setup: Setup, group: Group, who: str = "mai", **data: str) -> tuple[int, str]:
    fields = {"basis": "average", "comment": COMMENT} | data
    answer = setup.as_(who).post(f"/groups/{group.id}/finalise", data=fields)
    return answer.status_code, answer.text


def own(criteria: list[Criterion], *points: str) -> dict[str, str]:
    scores = {f"final-{c.id}": value for c, value in zip(criteria, points, strict=False)}
    return {"basis": "own"} | scores


def reopen(setup: Setup, group: Group, who: str = "mai", reason: str = "A mistake") -> int:
    answer = setup.as_(who).post(f"/groups/{group.id}/reopen", data={"reason": reason})
    return answer.status_code


def result(setup: Setup, group: Group) -> Result | None:
    with setup.world.uow() as uow:
        return uow.results.result(group.id)


def is_finalised(setup: Setup, group: Group) -> bool:
    found = result(setup, group)
    return found is not None and found.state is ResultState.FINALISED


def shown_mark(setup: Setup, group: Group, who: str = "mai") -> str | None:
    page = setup.as_(who).get(f"/groups/{group.id}").text
    found = re.search(r'<span id="final-mark">([\d.]+)</span>', page)
    return found[1] if found else None


def history(setup: Setup, group: Group) -> list[HistoryEntry]:
    with setup.world.uow() as uow:
        return list(uow.history.entries(group.id))


def revise(setup: Setup, group: Group, criteria: list[Criterion], who: str = "duc") -> int:
    fields = {f"points-{criterion.id}": "5" for criterion in criteria}
    return (
        setup.as_(who).post(f"/groups/{group.id}/mark", data=fields | {"submit": "y"}).status_code
    )


# --- The scenarios of US-09 ---


def test_accept_the_average(setup: Setup, group: Group, criteria: list[Criterion]) -> None:
    assert finalise(setup, group)[0] == 303

    assert shown_mark(setup, group) == "7.5"
    assert COMMENT in setup.as_("mai").get(f"/groups/{group.id}").text
    assert revise(setup, group, criteria) == 400
    page = setup.as_("duc").get(f"/groups/{group.id}").text
    assert "marks can no longer change" in page
    assert "You can still change your mark" not in page


def test_set_a_different_mark(setup: Setup, group: Group, criteria: list[Criterion]) -> None:
    before = setup.as_("duc").get(f"/groups/{group.id}").text.split("Submitted marks")[1]
    reason = "The panel agreed on this"

    status, _ = finalise(setup, group, **own(criteria, "4", "4"), reason=reason)

    assert status == 303
    assert shown_mark(setup, group) == "8"
    after = setup.as_("duc").get(f"/groups/{group.id}").text.split("Submitted marks")[1]
    assert after.startswith(before.split("</section>")[0])  # the graders' marks are unchanged
    assert reason in after


def test_reopen_a_result(setup: Setup, group: Group, criteria: list[Criterion]) -> None:
    finalise(setup, group)

    assert reopen(setup, group) == 303

    assert not is_finalised(setup, group)
    assert revise(setup, group, criteria) == 303
    # The comment is kept as a starting point.
    assert COMMENT in setup.as_("mai").get(f"/groups/{group.id}").text


def test_finalise_with_a_mark_missing(setup: Setup, group: Group) -> None:
    khoa = setup.world.person("Khoa")
    setup.as_("mai").post(f"/sessions/{setup.session.id}/graders", data={"email": khoa.email})

    status, page = finalise(setup, group)

    assert status == 400
    assert "Not submitted yet: Khoa." in page
    assert "Finalise without them" in page and "Cancel" in page
    assert COMMENT in page  # nothing has to be typed again
    assert not is_finalised(setup, group)
    assert finalise(setup, group, confirmed="yes")[0] == 303
    assert shown_mark(setup, group) == "7.5"


def test_a_grader_added_after_the_warning_needs_a_new_one(setup: Setup, group: Group) -> None:
    mai = setup.as_("mai")
    for name in ("Khoa", "Binh"):
        person = setup.world.person(name)
        mai.post(f"/sessions/{setup.session.id}/graders", data={"email": person.email})
        status, page = finalise(setup, group, confirmed="yes", asked=str(setup.duc.id))
        assert (status, name in page.split("Not submitted yet")[1]) == (400, True)
    found = re.search(r'name="asked" value="([^"]+)"', page)
    assert found

    assert finalise(setup, group, confirmed="yes", asked=found[1])[0] == 303


# --- BR-9 and mistakes ---


def test_nothing_to_finalise(setup: Setup, criteria: list[Criterion]) -> None:
    empty = setup.world.group(setup.session, 9)
    setup.world.mark(empty, setup.duc, "5", "5", draft=True)

    status, page = finalise(setup, empty, confirmed="yes")

    assert status == 400
    assert "At least one mark must be submitted first." in page


def test_an_instructor_who_marks_must_submit_first(
    setup: Setup, group: Group, criteria: list[Criterion]
) -> None:
    mai = setup.as_("mai")
    mai.post(f"/sessions/{setup.session.id}/graders", data={"email": setup.mai.email})

    status, page = finalise(setup, group, confirmed="yes")
    assert status == 403
    assert "Submit your own mark for this group first." in page
    assert "7.5" not in page

    assert revise(setup, group, criteria, who="mai") == 303
    assert finalise(setup, group)[0] == 303


def test_a_comment_is_needed(setup: Setup, group: Group) -> None:
    assert "Write a final comment first." in finalise(setup, group, comment=" \r\n ")[1]
    assert "too long" in finalise(setup, group, comment="x" * 10_001)[1]
    assert not is_finalised(setup, group)


@pytest.mark.parametrize(
    ("points", "problem"),
    [
        (("5.5", "4"), "C1: enter 0 to 5 points."),
        (("4",), "C2: enter 0 to 5 points."),
        (("4", "good"), "C2: enter 0 to 5 points."),
        (("4", "4"), "Give a reason for a mark that differs from the average."),
    ],
)
def test_mistakes_in_other_scores(
    setup: Setup, group: Group, criteria: list[Criterion], points: tuple[str, ...], problem: str
) -> None:
    status, page = finalise(setup, group, **own(criteria, *points))

    assert (status, problem in page) == (400, True)
    assert not is_finalised(setup, group)


def test_a_reason_that_is_too_long(setup: Setup, group: Group, criteria: list[Criterion]) -> None:
    assert finalise(setup, group, **own(criteria, "4", "4"), reason="x" * 1001)[0] == 400
    assert finalise(setup, group)[0] == 303
    assert reopen(setup, group, reason="x" * 1001) == 400
    assert reopen(setup, group, reason=" ") == 400


def test_scores_for_a_criterion_of_another_session(
    setup: Setup, group: Group, criteria: list[Criterion]
) -> None:
    foreign = setup.world.rubric(setup.other_session, 5)

    fields = own(criteria, "4", "4") | own(foreign, "4")

    assert finalise(setup, group, **fields, reason="x")[0] == 404


def test_other_scores_that_equal_the_average_need_no_reason(
    setup: Setup, group: Group, criteria: list[Criterion]
) -> None:
    assert finalise(setup, group, **own(criteria, "3.75", "3.75"))[0] == 303
    found = result(setup, group)
    assert found is not None and found.scores == []


def test_finalise_and_reopen_only_once(setup: Setup, group: Group) -> None:
    assert reopen(setup, group) == 400
    finalise(setup, group)
    assert "already finalised" in finalise(setup, group)[1]
    reopen(setup, group)
    assert reopen(setup, group) == 400


def test_finalise_again_with_other_scores(
    setup: Setup, group: Group, criteria: list[Criterion]
) -> None:
    for points in (("4", "4"), ("5", "5")):
        assert finalise(setup, group, **own(criteria, *points), reason="Agreed")[0] == 303
        assert reopen(setup, group) == 303
    finalise(setup, group)

    assert shown_mark(setup, group) == "7.5"


def test_marks_that_changed_while_the_page_was_open(
    setup: Setup, clock: Clock, group: Group, criteria: list[Criterion]
) -> None:
    page = setup.as_("mai").get(f"/groups/{group.id}").text
    found = re.search(r'name="seen" value="([^"]+)"', page)
    assert found
    clock.forward(seconds=30)
    revise(setup, group, criteria)

    status, page = finalise(setup, group, seen=found[1])

    assert status == 400
    assert "The marks changed while this page was open." in page
    assert not is_finalised(setup, group)


def test_a_mark_and_finalising_wait_for_each_other(
    setup: Setup, group: Group, criteria: list[Criterion]
) -> None:
    with setup.world.uow() as uow:
        uow.groups.lock(group.id)
        saving = InBackground(lambda: revise(setup, group, criteria))
        assert saving.is_waiting()
        uow.results.add(Result(group.id, ResultState.FINALISED))
        uow.commit()

    assert saving.result() == 400


def test_finalising_waits_for_a_mark_that_is_being_saved(setup: Setup, group: Group) -> None:
    # The second time, because adding the first result also waits, for another reason.
    finalise(setup, group)
    reopen(setup, group)
    with setup.world.uow() as uow:
        uow.groups.lock(group.id)
        finalising = InBackground(lambda: finalise(setup, group))
        assert finalising.is_waiting()
        mark = uow.marks.own(group.id, setup.duc.id)
        assert mark is not None
        for score in mark.scores:
            score.points = Decimal(5)
        uow.commit()

    assert finalising.result()[0] == 303
    assert history(setup, group)[-1].new_values["total"] == "8.5"  # not the old 7.5


# --- BR-15 and US-05 ---


def test_a_grader_added_after_finalising(
    setup: Setup, group: Group, criteria: list[Criterion]
) -> None:
    eight = setup.world.group(setup.session, 8)
    finalise(setup, group)
    khoa = setup.world.person("Khoa")
    setup.as_("mai").post(f"/sessions/{setup.session.id}/graders", data={"email": khoa.email})
    setattr(setup, "khoa", khoa)  # noqa: B010

    assert revise(setup, eight, criteria, who="khoa") == 303
    assert revise(setup, group, criteria, who="khoa") == 400
    page = setup.as_("khoa").get(f"/groups/{group.id}").text
    assert "finalised" in page
    assert "7.5" not in page and COMMENT not in page
    reopen(setup, group)
    assert revise(setup, group, criteria, who="khoa") == 303


def test_no_new_student_in_a_finalised_group(setup: Setup, group: Group) -> None:
    finalise(setup, group)
    address = f"/groups/{group.id}/students"

    assert setup.as_("mai").post(address, data={"name": "Khoa"}).status_code == 400
    reopen(setup, group)
    assert setup.as_("mai").post(address, data={"name": "Khoa"}).status_code == 303


# --- History (FR-13) ---


def test_finalising_and_reopening_are_recorded(
    setup: Setup, clock: Clock, group: Group, criteria: list[Criterion]
) -> None:
    finalise(setup, group, **own(criteria, "4", "4"), reason="Agreed by all")
    clock.forward(hours=1)
    reopen(setup, group, reason="Wrong group")

    done, undone = history(setup, group)
    assert (done.action, done.user_id, done.reason) == (
        Action.FINALISED,
        setup.mai.id,
        "Agreed by all",
    )
    assert (done.new_values["total"], done.new_values["basis"]) == ("8", "own scores")
    assert (undone.action, undone.reason) == (Action.REOPENED, "Wrong group")
    assert undone.old_values is not None
    assert undone.old_values["total"] == "8"
    assert undone.new_values == {"state": "grading"}


# --- Permissions ---


def test_who_may_finalise_and_reopen(setup: Setup, group: Group) -> None:
    people = ("nobody", "vy", "ha", "duc", "mai")

    assert [finalise(setup, group, who)[0] for who in people] == [401, 404, 404, 403, 303]
    assert [reopen(setup, group, who) for who in people] == [401, 404, 404, 403, 303]


def test_an_instructor_who_marks_sees_the_final_mark_but_no_graders_marks(
    setup: Setup, group: Group
) -> None:
    finalise(setup, group)
    mai = setup.as_("mai")
    mai.post(f"/sessions/{setup.session.id}/graders", data={"email": setup.mai.email})

    # M1 section 3: every instructor may see and export final marks.
    assert shown_mark(setup, group) == "7.5"
    page = mai.get(f"/groups/{group.id}").text
    assert "2 marks have been submitted" in page
    assert "Duc" not in page and "Lan" not in page
    assert reopen(setup, group) == 303


def test_who_sees_the_final_mark(setup: Setup, group: Group) -> None:
    finalise(setup, group)

    assert shown_mark(setup, group, "mai") == "7.5"
    assert shown_mark(setup, group, "duc") == "7.5"  # Duc has submitted
    page = setup.as_("duc").get(f"/sessions/{setup.session.id}").text
    assert 'badge final">finalised' in page
