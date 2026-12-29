"""What only a real browser can show: autosave, a lost connection, the timer and the keyboard.

uv run playwright install chromium
uv run pytest -m browser
"""

import socket
import threading
import time
from collections.abc import Iterator
from decimal import Decimal

import pytest
import uvicorn
from playwright.sync_api import Browser, Page, expect, sync_playwright

from conftest import Setup
from vingrade.grading.models import Group, Mark, MarkState
from vingrade.web.deps import COOKIE

pytestmark = pytest.mark.browser


@pytest.fixture(scope="module")
def chromium() -> Iterator[Browser]:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        yield browser
        browser.close()


@pytest.fixture
def server(setup: Setup) -> Iterator[str]:
    """The real app on a free port, with the test database."""
    with socket.socket() as free:
        free.bind(("127.0.0.1", 0))
        port = free.getsockname()[1]
    running = uvicorn.Server(uvicorn.Config(setup.world.app, port=port, log_level="warning"))
    thread = threading.Thread(target=running.run)
    thread.start()
    while not running.started:
        time.sleep(0.05)
    yield f"http://127.0.0.1:{port}"
    running.should_exit = True
    thread.join()


@pytest.fixture
def group(setup: Setup) -> Group:
    setup.world.rubric(setup.session, 2, 1)
    setup.world.group(setup.session, 8)
    return setup.world.group(setup.session, 7, "Linh", "An")


@pytest.fixture
def page(chromium: Browser, server: str, setup: Setup, group: Group) -> Iterator[Page]:
    """Duc's browser, with group 7 open."""
    context = chromium.new_context()
    token = setup.as_("duc").cookies[COOKIE]
    context.add_cookies([{"name": COOKIE, "value": token, "url": server}])
    page = context.new_page()
    page.goto(f"{server}/groups/{group.id}")
    yield page
    context.close()


def saved(setup: Setup, group: Group) -> Mark | None:
    with setup.world.uow() as uow:
        return uow.marks.own(group.id, setup.duc.id)


def test_a_change_is_saved_within_two_seconds(page: Page, setup: Setup, group: Group) -> None:
    """NFR-5, first half."""
    page.get_by_label("Overall comment").fill("Clear structure")
    page.get_by_role("radio", name="1.5 3/2 points").check()

    page.wait_for_timeout(2000)

    mark = saved(setup, group)
    assert mark is not None
    assert (mark.state, mark.overall_comment) == (MarkState.DRAFT, "Clear structure")
    expect(page.locator("#total")).to_have_text("1.5")
    page.reload()
    expect(page.get_by_label("Overall comment")).to_have_value("Clear structure")
    expect(page.get_by_role("radio", name="1.5 3/2 points")).to_be_checked()


def test_recover_from_a_lost_connection(page: Page, setup: Setup, group: Group) -> None:
    """US-06 and NFR-5, second half: 60 seconds without a connection."""
    comment = page.get_by_label("Overall comment")
    comment.fill("Before.")
    expect(page.locator("#status")).to_contain_text("Saved")

    page.context.set_offline(True)
    comment.press_sequentially(" Written without a connection.", delay=50)
    expect(page.locator("#status")).to_contain_text("no connection")
    page.wait_for_timeout(60_000)
    page.context.set_offline(False)

    expect(page.locator("#status")).to_contain_text("Saved", timeout=5000)
    mark = saved(setup, group)
    assert mark is not None
    assert mark.overall_comment == "Before. Written without a connection."


def test_submitting_without_a_connection_loses_nothing(
    page: Page, setup: Setup, group: Group
) -> None:
    page.get_by_role("radio", name="2 4/2 points").check()
    page.get_by_role("radio", name="1 2/2 points").last.check()
    page.context.set_offline(True)

    page.get_by_role("button", name="Submit").click()
    expect(page.locator("#status")).to_contain_text("no connection")
    page.context.set_offline(False)
    page.get_by_role("button", name="Submit").click()

    expect(page.locator("#state")).to_have_text("submitted")
    mark = saved(setup, group)
    assert mark is not None
    assert [score.points for score in mark.scores] == [Decimal(2), Decimal(1)]


def test_a_missing_criterion_is_named(page: Page, setup: Setup, group: Group) -> None:
    page.get_by_role("radio", name="2 4/2 points").check()
    page.get_by_role("button", name="Submit").click()

    expect(page.locator("#status")).to_have_text("Choose a level for: C2.")


def test_show_overtime(page: Page) -> None:
    """US-17, with a browser clock that we move ourselves. The limits are 5 and 3 minutes."""
    page.clock.install()
    page.reload()
    timer = page.locator("#timer")
    expect(timer).to_have_text("Timer 5:00")

    timer.click()
    page.clock.run_for(4 * 60_000)
    expect(timer).to_have_text("Talk 1:00")
    page.clock.run_for(75_000)
    expect(timer).to_have_text("Talk +0:15 over")

    page.reload()  # for example after submitting
    expect(timer).to_contain_text("over")
    timer.click()
    expect(timer).to_contain_text("Q&A")
    timer.click()
    expect(timer).to_have_text("Timer 5:00")


def test_mark_with_only_the_keyboard(page: Page, setup: Setup, group: Group) -> None:
    """NFR-8: Tab moves on, the arrow keys choose a level, Enter presses the button."""
    page.get_by_role("radio").first.focus()
    page.keyboard.press("ArrowRight")
    page.keyboard.press("Tab")
    page.keyboard.type("Good slides")
    page.keyboard.press("Tab")
    page.keyboard.press("ArrowRight")
    for _ in range(3):  # comment, overall comment, button
        page.keyboard.press("Tab")
    page.keyboard.press("Enter")

    expect(page.locator("#state")).to_have_text("submitted")
    mark = saved(setup, group)
    assert mark is not None
    assert [score.points for score in mark.scores] == [Decimal("0.5"), Decimal("0.5")]
    assert mark.scores[0].comment == "Good slides"


def test_the_page_does_not_save_after_somebody_else_signs_in(
    page: Page, setup: Setup, group: Group, server: str
) -> None:
    token = setup.as_("lan").cookies[COOKIE]
    page.context.add_cookies([{"name": COOKIE, "value": token, "url": server}])

    page.get_by_label("Overall comment").fill("Duc's private note")

    expect(page.locator("#status")).to_contain_text("Someone else has signed in")
    with setup.world.uow() as uow:
        assert uow.marks.own(group.id, setup.lan.id) is None
