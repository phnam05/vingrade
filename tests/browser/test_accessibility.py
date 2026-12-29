"""NFR-8: automatic accessibility scan (axe) of every page, against WCAG 2.2 level A and AA.

A scan finds only part of the problems. NFR-8 also needs a check by a person with a keyboard.
"""

import pytest
from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import Browser

from conftest import Setup
from vingrade.data.stand_ins import PracticeAssistant
from vingrade.web.deps import COOKIE

pytestmark = pytest.mark.browser
RULES = {"runOnly": ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]}


def test_every_page(chromium: Browser, server: str, setup: Setup) -> None:
    setup.world.app.state.assistant = PracticeAssistant()
    setup.world.rubric(setup.session, 5, 5)
    groups = [setup.world.group(setup.session, n, "Linh", "An") for n in range(1, 8)]
    for group in groups:
        setup.world.mark(group, setup.duc, "5", "5", notes=("clear", "good"), comment="nice")
        setup.world.mark(group, setup.lan, "2", "3", notes=("too fast",))
    mai = setup.as_("mai")
    done = {"basis": "average", "comment": "Good talk", "confirmed": "yes"}
    mai.post(f"/groups/{groups[0].id}/finalise", data=done)
    mai.post(f"/groups/{groups[1].id}/draft")
    empty = setup.world.session(setup.course, setup.duc, name="Not started")

    session = f"/sessions/{setup.session.id}"
    pages = {
        "nobody": ["/sign-in"],
        "mai": [
            "/",
            f"/courses/{setup.course.id}",
            session,
            f"{session}/rubric",
            f"{session}/groups",
            f"{session}/results",
            f"{session}/progress",
            f"{session}/comparison",
            f"/groups/{groups[0].id}",
            f"/groups/{groups[0].id}/history",
            f"/groups/{groups[1].id}",
            f"/groups/{groups[1].id}/edit",
            f"/sessions/{empty.id}/rubric",
            f"/sessions/{empty.id}/groups",
            "/groups/unknown",
        ],
        "duc": [session, f"{session}/rubric", f"/groups/{groups[2].id}"],
    }
    problems = []
    for who, addresses in pages.items():
        context = chromium.new_context()
        if who != "nobody":
            token = setup.as_(who).cookies[COOKIE]
            context.add_cookies([{"name": COOKIE, "value": token, "url": server}])
        page = context.new_page()
        for address in addresses:
            page.goto(server + address)
            for one in Axe().run(page, options=RULES).response["violations"]:
                where = [node["target"] for node in one["nodes"]][:3]
                problems.append(f"{who} {address}: {one['id']} ({one['impact']}) {where}")
        context.close()
    assert problems == []
