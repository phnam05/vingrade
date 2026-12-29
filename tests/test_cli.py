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
