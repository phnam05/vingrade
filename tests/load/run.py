"""Speed test for NFR-6: 10 graders at once on 100 groups. 95% of requests within 500 ms.

Run by hand: uv run python tests/load/run.py
It starts its own database and server on this computer, with invented data. The requirement is
about the deployed app, so run it there as well before the release.
"""

import random
import socket
import subprocess
import sys
import tempfile
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from os import environ
from pathlib import Path

import httpx2
import pixeltable_pgserver

sys.path.insert(0, str(Path(__file__).parents[1]))
from conftest import Clock, World
from vingrade.data.database import migrate
from vingrade.grading.models import Criterion, Group, User
from vingrade.web.app import create_app
from vingrade.web.deps import COOKIE
from vingrade.web.settings import Settings

GRADERS, GROUPS, LIMIT_MS = 10, 100, 500
Times = dict[str, list[float]]


def grade(address: str, cookie: str, groups: list[Group], criteria: list[Criterion]) -> Times:
    """What one grader's browser does: open a group, save twice, submit, look at the list."""
    times: Times = defaultdict(list)
    rng = random.Random(cookie)  # noqa: S311 (only the order of the groups)
    headers = {"Origin": address, "Accept": "application/json"}
    with httpx2.Client(base_url=address, cookies={COOKIE: cookie}, headers=headers) as client:

        def ask(name: str, method: str, path: str, **more: object) -> None:
            start = time.perf_counter()
            answer = client.request(method, path, **more)  # type: ignore[arg-type]
            times[name].append((time.perf_counter() - start) * 1000)
            if answer.status_code >= 400:
                raise RuntimeError(f"{path}: {answer.status_code} {answer.text[:200]}")

        for group in rng.sample(groups, len(groups)):
            ask("Open a group", "GET", f"/groups/{group.id}")
            fields = {f"points-{one.id}": "1" for one in criteria} | {"overall": "good pace"}
            ask("Save a draft", "POST", f"/groups/{group.id}/mark", data=fields)
            fields[f"comment-{criteria[0].id}"] = "clear slides"
            ask("Save a draft", "POST", f"/groups/{group.id}/mark", data=fields)
            ask("Submit", "POST", f"/groups/{group.id}/mark", data=fields | {"submit": "yes"})
            ask("List of groups", "GET", f"/sessions/{group.session_id}")
    return times


def main() -> None:
    folder = tempfile.mkdtemp()
    database = pixeltable_pgserver.get_server(Path(folder) / "db")
    app = create_app(Settings(database_url=database.get_uri(), secure_cookies=False))
    migrate(app.state.engine)
    clock = Clock()
    clock.now = time_now = app.state.clock()
    world = World(app, clock)
    mai = world.person("Mai", creates_courses=True)
    graders: list[User] = [world.person(f"Grader {n}") for n in range(GRADERS)]
    session = world.session(world.course("Course", mai, *graders), *graders)
    criteria = world.rubric(session, 3, 3, 4)
    groups = [world.group(session, n, "A", "B", "C") for n in range(1, GROUPS + 1)]
    cookies = [world.browser_of(one).cookies[COOKIE] for one in graders]

    with socket.socket() as free:
        free.bind(("127.0.0.1", 0))
        port = free.getsockname()[1]
    command = [sys.executable, "-m", "uvicorn", "vingrade.web.app:app", "--no-access-log"]
    settings = {"DATABASE_URL": database.get_uri(), "VINGRADE_SECURE_COOKIES": "0"}
    server = subprocess.Popen(  # noqa: S603 (fixed command)
        [*command, "--port", str(port), "--log-level", "warning"], env=environ | settings
    )
    address = f"http://127.0.0.1:{port}"
    try:
        while True:
            try:
                httpx2.get(f"{address}/health")
                break
            except httpx2.TransportError:
                time.sleep(0.2)
        started = time.perf_counter()
        with ThreadPoolExecutor(GRADERS) as pool:
            found = pool.map(lambda one: grade(address, one, groups, criteria), cookies)
            total: Times = defaultdict(list)
            for times in found:
                for name, values in times.items():
                    total[name] += values
        seconds = time.perf_counter() - started
    finally:
        server.terminate()
        server.wait()
        app.state.engine.dispose()
        database.cleanup()

    everything = [one for values in total.values() for one in values]
    print(
        f"{time_now:%Y-%m-%d %H:%M} UTC, {len(everything)} requests in {seconds:.0f} s, no errors"
    )
    for name, values in [*total.items(), ("All", everything)]:
        values.sort()
        middle, most = values[len(values) // 2], values[int(len(values) * 0.95)]
        print(f"{name:15} median {middle:5.0f} ms   95% within {most:5.0f} ms")
    if everything[int(len(everything) * 0.95)] > LIMIT_MS:
        raise SystemExit(f"Too slow: the limit is {LIMIT_MS} ms.")


if __name__ == "__main__":
    main()
