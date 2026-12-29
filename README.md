# VinGrade

A web app for courses where several graders mark the same student presentation. Graders mark independently, and the instructor gives each group one final mark with feedback.

COMP5320 Advanced Software Engineering, team project, Track A.

## What to do

| Who | First: review M1, by Thu Dec 31 | Then |
|---|---|---|
| Long | [Task 01](tasks/01-review-m1.md), your part | [Task 02: check the architecture and UML](tasks/02-architecture.md), by Sat Jan 2. First version: [pull request 5](https://github.com/phnam05/vingrade/pull/5) |
| Kiên | [Task 01](tasks/01-review-m1.md), your part | [Task 03: check the skeleton and CI](tasks/03-skeleton-and-ci.md), by Sat Jan 2. First version: [pull request 4](https://github.com/phnam05/vingrade/pull/4) |
| Huy | [Task 01](tasks/01-review-m1.md), your part | [Task 04: complete the test strategy](tasks/04-test-strategy.md), by Sat Jan 2. First version: [pull request 6](https://github.com/phnam05/vingrade/pull/6) |
| Duy Anh | [Task 01](tasks/01-review-m1.md), your part | [Task 05: complete the milestone report](tasks/05-milestone-report.md), by Sun Jan 3. First version: [pull request 7](https://github.com/phnam05/vingrade/pull/7) |

All deadlines are at 23:59. Tasks 02 to 05 have a first version on their own branch, which you check and complete. Open the pull request and click **Files changed** to read it. Each task file says what to make, how to make it, how to check that it is right, and how to hand it back. New to the project? Read [the project guide](docs/project-guide.md) first (5 minutes).

## Working with your AI agent

1. Accept the GitHub invitation (check your email). You can read everything before that, but you can't hand work back.
2. Paste this into your coding agent, with your own name and task number:

   > Clone https://github.com/phnam05/vingrade, read AGENTS.md, and help me with task 01. My name is Long. Explain the task to me in simple words first, then show me your plan. Don't change anything until I approve it.

3. When it is finished, run the checks in section 5 of your task yourself.
4. Tell your agent: "Commit my work on the branch named in the task, push it and open a pull request with my check results." Then message Nam.

**Not using a coding agent?** For tasks 01, 02, 04 and 05, give any AI chat your task file, `AGENTS.md` and the context files the task lists. Then send your result to Nam in the group chat. Task 03 needs a coding agent or your own terminal.

## How a task goes from start to finish

```bash
git switch main
git pull
git switch -c <branch name from your task>   # tasks 02 to 05: leave out -c, the branch exists
# work in small steps, and commit after each one
git add <files>
git commit -m "Say what changed"
git push -u origin <branch name>
```

For task 01, open a pull request on GitHub. For tasks 02 to 05 it is already open. Paste in your check results, and ask the reviewer named in the task. **Never push to `main`.** Merge only after the reviewer approves.

Everyone adds to `docs/ai-log.md` and the files in `docs/contributions/`, so Git may report a conflict there. Keep both people's text, and never delete someone else's entry.

## Running the app

You need [uv](https://docs.astral.sh/uv/getting-started/installation/). It installs the right Python version and a private PostgreSQL for you, so you need no Docker and no database of your own.

```bash
uv sync --locked
uv run vingrade dev
```

Open <http://127.0.0.1:8000>. Press Ctrl+C to stop. The database is kept in the folder `.devdb`; delete that folder to start again with an empty one.

There is no public registration. In a second terminal, create an instructor and open the link that it prints:

```bash
uv run vingrade create-instructor mai@example.com "Mai Tran"
```

Or fill the app with an invented course in the middle of grading: 32 groups, 97 students and three graders. The command prints their passwords once:

```bash
uv run vingrade demo
```

Someone lost their password and has no instructor to ask? `uv run vingrade reset-link mai@example.com`.

| Setting (environment variable) | Meaning |
|---|---|
| `DATABASE_URL` | Address of a PostgreSQL database. Without it, the private one is used |
| `VINGRADE_PUBLIC_URL` | Address people use, for links that are copied |
| `VINGRADE_SECURE_COOKIES` | `0` allows signing in without HTTPS. For local use only |
| `GEMINI_API_KEY` | Key for the AI features. Without it, everything else works. **Never put it in a file in this repository** |
| `GEMINI_MODEL` | Another Gemini model than `gemini-3.8-flash` |
| `VINGRADE_PRACTICE_AI` | `1` shows pretend AI texts that are clearly marked, to try the pages without a key. Nothing is sent |

### With Docker

**Not tried yet:** the files were written on a computer without Docker (task 21).

```bash
docker compose up --build
docker compose exec app vingrade demo
```

## Checking your code

Run these before you push. GitHub runs the first four on every pull request. The last one checks that every branch of the rules is tested (NFR-10); run it yourself until it is added to CI.

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy src
uv run pytest --cov=vingrade --cov-fail-under=80
uv run coverage report --include="*/grading/*" --fail-under=100
```

The tests in `tests/browser` open a real browser, for what the other tests cannot show: autosave, a lost connection (one test really waits 60 seconds), the timer and the keyboard. Run them before a release, and after changing the marking page:

```bash
uv run playwright install chromium
uv run pytest -m browser
```

To correct the formatting automatically, run `uv run ruff format .`

Two more checks before a release:

```bash
uv run python tests/load/run.py    # speed with 10 graders at once (NFR-6)
```

The security scans are listed in [docs/security/sast.md](docs/security/sast.md).
