"""The commands that the team runs (FR-18)."""

import re

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from conftest import World
from vingrade import cli


@pytest.fixture(autouse=True)
def use_test_database(app: FastAPI, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", app.state.settings.database_url)
    monkeypatch.setattr(cli, "utc_now", app.state.clock)


def test_create_instructor_prints_a_link(
    capsys: pytest.CaptureFixture[str], anonymous: TestClient
) -> None:
    cli.main(["create-instructor", "mai@example.com", "Mai Tran"])

    link = re.search(r"http://127\.0\.0\.1:8000(/link/\S+)", capsys.readouterr().out)
    assert link
    assert anonymous.get(link[1]).status_code == 200


def test_reset_link(capsys: pytest.CaptureFixture[str], world: World) -> None:
    world.person("Duc")

    cli.main(["reset-link", "duc@example.com"])

    assert "/link/" in capsys.readouterr().out


def test_mistakes_are_explained() -> None:
    with pytest.raises(SystemExit, match="valid email"):
        cli.main(["create-instructor", "mai", "Mai Tran"])


def test_demo_data(
    capsys: pytest.CaptureFixture[str], app: FastAPI, world: World, anonymous: TestClient
) -> None:
    cli.main(["demo"])

    passwords = dict(re.findall(r"(\S+@example\.com)  (\S+)", capsys.readouterr().out))
    assert len(passwords) == len(set(passwords.values())) == 4
    with world.uow() as uow:
        mai = uow.accounts.user_by_email("mai.demo@example.com")
        assert mai is not None
        [(course, _)] = uow.courses.courses_of(mai.id)
        [session] = uow.courses.sessions_of(course.id)
        listed = uow.groups.groups_of(session.id)
        assert (len(listed), sum(len(one.students) for one in listed)) == (32, 97)
        assert len(uow.results.finalised_in_session(session.id)) == 6
        assert sorted(uow.marks.counts_by_grader(session.id).values()) == [20, 28, 28]
    page = world.browser_of(mai).get(f"/sessions/{session.id}/comparison")
    assert "Based on the 20 groups" in page.text
    answer = anonymous.post("/sign-in", data={"email": mai.email, "password": passwords[mai.email]})
    assert answer.status_code == 303

    with pytest.raises(SystemExit, match="already there"):
        cli.main(["demo"])
