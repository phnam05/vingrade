"""US-06, US-07, US-08 and US-11: mark a group, independently, with a record of every change."""

from collections.abc import Sequence
from decimal import Decimal
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from httpx2 import Response
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from conftest import Clock, InBackground, Setup
from vingrade.data.repositories import SqlHistory
from vingrade.grading.models import (
    Action,
    Criterion,
    GraderAssignment,
    Group,
    HistoryEntry,
    Mark,
    MarkState,
)

SECRET_NOTE = "a note that only its writer may see"  # noqa: S105


@pytest.fixture
def criteria(setup: Setup) -> list[Criterion]:
    """Six criteria with 10 points together, as in the examples of M1."""
    return setup.world.rubric(setup.session, 2, 2, 2, 2, 1, 1)


@pytest.fixture
def group(setup: Setup, criteria: list[Criterion]) -> Group:
    return setup.world.group(setup.session, 7, "Linh", "An")


def send(
    client: TestClient,
    group: Group,
    criteria: list[Criterion],
    points: Sequence[str | None],
    submit: bool = False,
    note: str = "",
) -> Response:
    """What the page sends. None means that no level was chosen."""
    fields = {f"comment-{criterion.id}": "" for criterion in criteria}
    for criterion, value in zip(criteria, points, strict=False):
        if value is not None:
            fields[f"points-{criterion.id}"] = value
    fields["overall"] = note
    if submit:
        fields["submit"] = "yes"
    return client.post(
        f"/groups/{group.id}/mark", data=fields, headers={"Accept": "application/json"}
    )


def mark_of(setup: Setup, group: Group, who: str = "duc") -> Mark:
    with setup.world.uow() as uow:
        mark = uow.marks.own(group.id, getattr(setup, who).id)
    assert mark is not None
    return mark


def history(setup: Setup, group: Group) -> list[HistoryEntry]:
    with setup.world.uow() as uow:
        return list(uow.history.entries(group.id))


FULL = ["2", "2", "1.5", "1", "1", "0"]  # 7.5
SIX = ["1", "1", "1", "1", "1", "1"]
SEVEN = ["2", "1", "1", "1", "1", "1"]


# --- US-06: mark a group ---


def test_keep_a_draft(setup: Setup, group: Group, criteria: list[Criterion]) -> None:
    duc = setup.as_("duc")
    answer = send(duc, group, criteria, ["2", "1.5"], note="Good start")
    assert answer.json() == {"state": "draft", "total": "3.5"}

    page = duc.get(f"/groups/{group.id}").text

    assert page.count("checked") == 2
    assert "Good start" in page
    assert '<span class="badge warn" id="state">draft</span>' in page
    assert history(setup, group) == []


def test_submit_a_complete_mark(setup: Setup, group: Group, criteria: list[Criterion]) -> None:
    duc = setup.as_("duc")

    assert send(duc, group, criteria, FULL, submit=True).json()["state"] == "submitted"

    page = duc.get(f"/groups/{group.id}").text
    assert '<span class="badge ok" id="state">submitted</span>' in page
    assert '<td class="num" id="average">7.5</td>' in page
    assert mark_of(setup, group).submitted_at == setup.world.clock.now


def test_block_an_incomplete_mark(setup: Setup, group: Group, criteria: list[Criterion]) -> None:
    duc = setup.as_("duc")

    answer = send(duc, group, criteria, [*FULL[:2], None, *FULL[3:]], submit=True, note="Nice")

    assert answer.status_code == 400
    assert answer.json()["problems"] == ["Choose a level for: C3."]
    mark = mark_of(setup, group)
    assert mark.state is MarkState.DRAFT
    assert mark.overall_comment == "Nice"  # nothing that was typed is lost


def test_zero_points_is_a_score(setup: Setup, group: Group, criteria: list[Criterion]) -> None:
    answer = send(setup.as_("duc"), group, criteria, ["0"] * 6, submit=True)

    assert answer.json() == {"state": "submitted", "total": "0"}


def test_the_page_works_without_scripts(
    setup: Setup, group: Group, criteria: list[Criterion]
) -> None:
    fields = {f"points-{c.id}": value for c, value in zip(criteria, FULL, strict=True)}

    answer = setup.as_("duc").post(f"/groups/{group.id}/mark", data=fields | {"submit": "yes"})

    assert answer.headers["location"] == f"/groups/{group.id}"
    assert mark_of(setup, group).state is MarkState.SUBMITTED


def test_values_that_the_page_never_sends(
    setup: Setup, group: Group, criteria: list[Criterion]
) -> None:
    duc = setup.as_("duc")
    other = setup.world.rubric(setup.other_session, 2)[0]
    address = f"/groups/{group.id}/mark"

    assert send(duc, group, criteria, ["1.7"]).status_code == 400  # not a level
    assert send(duc, group, criteria, ["2.5"]).status_code == 400  # above the maximum
    assert send(duc, group, criteria, ["many"]).status_code == 400
    assert send(duc, group, criteria, [], note="x" * 5001).status_code == 400
    assert duc.post(address, data={f"points-{other.id}": "1"}).status_code == 404
    assert duc.post(address, data={f"comment-{other.id}": "x"}).status_code == 404
    with setup.world.uow() as uow:
        assert uow.marks.own(group.id, setup.duc.id) is None
    # Fields that mean nothing are ignored.
    assert duc.post(address, data={"points-" + "-" * 36: "1", "x": "y"}).status_code == 303


def test_no_rubric_yet(setup: Setup) -> None:
    group = setup.world.group(setup.session, 1)
    duc = setup.as_("duc")

    assert "There is no rubric yet" in duc.get(f"/groups/{group.id}").text
    assert send(duc, group, [], []).status_code == 400


# --- US-07: grade independently ---


@pytest.fixture
def lan_submitted(setup: Setup, group: Group) -> Mark:
    return setup.world.mark(group, setup.lan, *SEVEN, comment=SECRET_NOTE, notes=(SECRET_NOTE,))


@pytest.mark.usefixtures("lan_submitted")
def test_hide_marks_before_submission(setup: Setup, group: Group) -> None:
    page = setup.as_("duc").get(f"/groups/{group.id}").text

    assert "1 mark has been submitted." in page
    for hidden in (SECRET_NOTE, "Average", "Lan", "Submitted marks"):
        assert hidden not in page


@pytest.mark.usefixtures("lan_submitted")
def test_hide_marks_from_direct_requests(
    setup: Setup, group: Group, criteria: list[Criterion]
) -> None:
    duc = setup.as_("duc")
    answers = [
        duc.get(f"/groups/{group.id}", headers={"Accept": "application/json"}),
        duc.get(f"/sessions/{setup.session.id}"),
        send(duc, group, criteria, ["1"]),  # saving a draft
        send(duc, group, criteria, ["1"], submit=True),  # a refused submission
        duc.get(f"/groups/{group.id}/mark"),
    ]

    for answer in answers:
        assert SECRET_NOTE not in answer.text
        assert "Average" not in answer.text


@pytest.mark.usefixtures("lan_submitted")
def test_hidden_marks_are_never_loaded(
    setup: Setup, group: Group, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail(*_: object) -> None:
        raise AssertionError("hidden marks were loaded")

    monkeypatch.setattr("vingrade.data.repositories.SqlMarks.submitted", fail)

    assert setup.as_("duc").get(f"/groups/{group.id}").status_code == 200


@pytest.mark.usefixtures("lan_submitted")
def test_show_marks_after_submission(setup: Setup, group: Group, criteria: list[Criterion]) -> None:
    khoa = setup.world.person("Khoa")
    with setup.world.uow() as uow:
        uow.courses.add_assignment(GraderAssignment(setup.session.id, khoa.id))
        uow.commit()
    setup.world.mark(group, khoa, "2", draft=True, comment="an unfinished thought")
    duc = setup.as_("duc")

    send(duc, group, criteria, SIX, submit=True)

    page = duc.get(f"/groups/{group.id}").text
    assert SECRET_NOTE in page
    assert '<td class="num" id="average">6.5</td>' in page
    assert "an unfinished thought" not in page
    assert "Khoa" not in page


def test_prevent_withdrawal_after_viewing(
    setup: Setup, group: Group, criteria: list[Criterion]
) -> None:
    duc = setup.as_("duc")
    send(duc, group, criteria, SIX, submit=True)

    assert duc.delete(f"/groups/{group.id}/mark").status_code == 405
    # Saving without "submit" is what a draft does. It must not turn the mark back into one.
    assert send(duc, group, criteria, SIX).json()["state"] == "submitted"
    assert send(duc, group, criteria, SIX[:5]).status_code == 400

    mark = mark_of(setup, group)
    assert mark.state is MarkState.SUBMITTED
    assert [score.points for score in mark.scores] == [1] * 6


@pytest.mark.usefixtures("lan_submitted")
def test_hide_marks_from_an_instructor_who_is_also_grading(
    setup: Setup, group: Group, criteria: list[Criterion]
) -> None:
    mai = setup.as_("mai")
    assert SECRET_NOTE in mai.get(f"/groups/{group.id}").text  # not marking yet
    mai.post(f"/sessions/{setup.session.id}/graders", data={"email": setup.mai.email})

    assert SECRET_NOTE not in mai.get(f"/groups/{group.id}").text
    send(mai, group, criteria, SIX)
    assert SECRET_NOTE not in mai.get(f"/groups/{group.id}").text
    send(mai, group, criteria, SIX, submit=True)
    assert SECRET_NOTE in mai.get(f"/groups/{group.id}").text


# --- US-08: marks and averages for the instructor ---


def test_see_submitted_marks(setup: Setup, group: Group) -> None:
    khoa = setup.world.person("Khoa")
    setup.world.mark(group, setup.duc, "2", "2", "2", "1", "1", "0.5")  # 8.5
    setup.world.mark(group, setup.lan, "2", "2", "2", "1", "1", "0")  # 8
    setup.world.mark(group, khoa, *SIX)  # 6

    page = setup.as_("mai").get(f"/groups/{group.id}").text

    for total in ("8.5", "8", "6"):
        assert f'<td class="num">{total}</td></tr>' in page
    assert '<td class="num" id="average">7.5</td>' in page
    assert 'id="mark"' not in page  # no form, because Mai is not marking


def test_leave_drafts_out_of_the_average(setup: Setup, group: Group) -> None:
    khoa = setup.world.person("Khoa")
    setup.world.mark(group, setup.duc, "2", "2", "2", "2", "0", "0")  # 8
    setup.world.mark(group, setup.lan, *SIX)  # 6
    setup.world.mark(group, khoa, "0", draft=True, comment="an unfinished thought")

    page = setup.as_("mai").get(f"/groups/{group.id}").text

    assert '<td class="num" id="average">7</td>' in page
    assert "an unfinished thought" not in page and "Khoa" not in page


def test_no_marks_yet(setup: Setup, group: Group) -> None:
    assert "No marks have been submitted yet" in setup.as_("mai").get(f"/groups/{group.id}").text


# --- US-02: graders who are removed (BR-15) ---


def test_a_removed_graders_mark_still_counts(
    setup: Setup, group: Group, criteria: list[Criterion]
) -> None:
    duc, mai = setup.as_("duc"), setup.as_("mai")
    send(duc, group, criteria, SIX, submit=True)

    mai.post(f"/sessions/{setup.session.id}/graders/{setup.duc.id}/remove")

    assert duc.get(f"/groups/{group.id}").status_code == 404
    assert send(duc, group, criteria, SEVEN).status_code == 404
    assert '<td class="num" id="average">6</td>' in mai.get(f"/groups/{group.id}").text


# --- US-11: record every change ---


def test_record_a_revised_mark(
    setup: Setup, clock: Clock, group: Group, criteria: list[Criterion]
) -> None:
    duc = setup.as_("duc")
    send(duc, group, criteria, SIX, submit=True)
    clock.forward(minutes=10)

    send(duc, group, criteria, SEVEN, note="Better than I thought")

    first, second = history(setup, group)
    assert (first.action, first.old_values) == (Action.SUBMITTED, None)
    assert second.action is Action.REVISED
    assert (second.user_id, second.created_at) == (setup.duc.id, clock.now)
    assert second.old_values is not None
    assert (second.old_values["total"], second.new_values["total"]) == ("6", "7")
    old, new = second.old_values["scores"], second.new_values["scores"]
    assert isinstance(old, list) and isinstance(new, list)
    assert (old[0], new[0]) == (
        {"criterion": "C1", "points": "1", "comment": ""},
        {"criterion": "C1", "points": "2", "comment": ""},
    )
    assert second.new_values["overall_comment"] == "Better than I thought"


def test_saving_without_a_change_adds_no_entry(
    setup: Setup, group: Group, criteria: list[Criterion]
) -> None:
    duc = setup.as_("duc")
    send(duc, group, criteria, SIX, submit=True)
    send(duc, group, criteria, SIX, submit=True)

    assert len(history(setup, group)) == 1


def test_keep_the_history_unchanged(setup: Setup, group: Group, criteria: list[Criterion]) -> None:
    send(setup.as_("duc"), group, criteria, SIX, submit=True)
    (entry,) = history(setup, group)

    mai = setup.as_("mai")
    for address in (f"/history/{entry.id}", f"/groups/{group.id}/history/{entry.id}"):
        assert mai.delete(address).status_code in (404, 405)
        assert mai.post(address, data={"reason": "x"}).status_code in (404, 405)
    # Even a direct command to the database is refused.
    for command in ("DELETE FROM history", "UPDATE history SET reason = 'x'"):
        with setup.world.app.state.engine.begin() as connection, pytest.raises(DBAPIError):
            connection.execute(text(command))
    assert len(history(setup, group)) == 1


def test_mark_and_history_are_saved_together_or_not_at_all(
    setup: Setup, group: Group, criteria: list[Criterion], monkeypatch: pytest.MonkeyPatch
) -> None:
    """NFR-4: a failure between the two."""
    send(setup.as_("duc"), group, criteria, SIX, submit=True)

    def fail(*_: object) -> None:
        raise ConnectionError("the database went away")

    monkeypatch.setattr(SqlHistory, "add", fail)
    with pytest.raises(ConnectionError):
        send(setup.as_("duc"), group, criteria, SEVEN)

    assert sum((s.points or Decimal(0)) for s in mark_of(setup, group).scores) == 6
    assert len(history(setup, group)) == 1


def test_a_mark_waits_for_a_change_of_the_setup(
    setup: Setup, group: Group, criteria: list[Criterion]
) -> None:
    """Duc is removed at the same moment as they submit."""
    duc = setup.as_("duc")
    with setup.world.uow() as uow:
        uow.courses.lock_session(setup.session.id)
        saving = InBackground(lambda: send(duc, group, criteria, SIX, submit=True))
        assert saving.is_waiting()
        assignment = uow.courses.assignment(setup.session.id, setup.duc.id)
        assert assignment is not None
        uow.courses.delete_assignment(assignment)
        uow.commit()

    assert saving.result().status_code == 404
    assert history(setup, group) == []


# --- US-17: timer and next group (the timer itself is tested in a browser) ---


def test_see_the_next_group(setup: Setup, group: Group) -> None:
    eight = setup.world.group(setup.session, 8)

    page = setup.as_("duc").get(f"/groups/{group.id}").text
    assert f'Next: <a href="/groups/{eight.id}">Group 8' in page
    assert 'id="timer"' in page
    last = setup.as_("duc").get(f"/groups/{eight.id}").text
    assert "This is the last group" in last
    assert f'<a href="/groups/{group.id}">← Group 7' in last


def test_the_timer_uses_the_limits_of_the_session_or_the_group(setup: Setup, group: Group) -> None:
    address = f"/groups/{group.id}"
    assert 'data-talk="300" data-qa="180"' in setup.as_("duc").get(address).text

    data = {"name": "Group 7", "presentation": "7", "qa": ""}
    setup.as_("mai").post(f"{address}/edit", data=data)

    assert 'data-talk="420" data-qa="180"' in setup.as_("duc").get(address).text


# --- Permissions ---

PEOPLE = ("nobody", "vy", "ha", "mai", "duc")


def test_who_may_open_a_group(setup: Setup, group: Group) -> None:
    statuses = [setup.as_(who).get(f"/groups/{group.id}").status_code for who in PEOPLE]

    assert statuses == [303, 404, 404, 200, 200]
    assert setup.as_("duc").get(f"/groups/{uuid4()}").status_code == 404


def test_who_may_mark(setup: Setup, group: Group, criteria: list[Criterion]) -> None:
    """Mai is an instructor who does not mark in this session."""
    statuses = [send(setup.as_(who), group, criteria, SIX).status_code for who in PEOPLE]

    assert statuses == [401, 404, 404, 403, 200]


def test_the_list_shows_my_own_progress(
    setup: Setup, group: Group, criteria: list[Criterion]
) -> None:
    eight = setup.world.group(setup.session, 8)
    setup.world.group(setup.session, 9)
    duc = setup.as_("duc")
    send(duc, group, criteria, SIX, submit=True)
    send(duc, eight, criteria, ["1"])

    page = duc.get(f"/sessions/{setup.session.id}").text

    states = ['badge ok">submitted', 'badge warn">draft', 'badge">not started']
    assert [page.count(state) for state in states] == [1, 1, 1]
    assert "not started" not in setup.as_("mai").get(f"/sessions/{setup.session.id}").text


# --- A shared computer (found by the permission reviewer) ---


def test_an_open_page_is_not_saved_under_the_next_persons_name(
    setup: Setup, group: Group, criteria: list[Criterion]
) -> None:
    """Duc's page is still open when Lan signs in on the same browser."""
    page = setup.as_("duc").get(f"/groups/{group.id}").text
    assert f'name="grader" value="{setup.duc.id}"' in page
    fields = {f"points-{criterion.id}": "1" for criterion in criteria}
    address = f"/groups/{group.id}/mark"

    for owner in (str(setup.duc.id), "nonsense"):
        answer = setup.as_("lan").post(address, data=fields | {"grader": owner})
        assert answer.status_code == 403
        assert "Someone else has signed in" in answer.text
    with setup.world.uow() as uow:
        assert uow.marks.own(group.id, setup.lan.id) is None

    own = fields | {"grader": str(setup.lan.id)}
    assert setup.as_("lan").post(address, data=own).status_code == 303
