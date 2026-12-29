# VinGrade

A web app for courses where several graders mark the same student presentation. Graders mark independently, and the instructor gives each group one final mark with feedback.

COMP5320 Advanced Software Engineering, team project, Track A.

## What to do now

**By Sat Jan 2, 23:59: review your two parts.** Everything for the January 4 deadline is written and merged, but no teammate has checked it yet.

| Who | First: your part of M1 | Then: your part of M2 | Comment on M2 here |
|---|---|---|---|
| Long | [Task 01](tasks/01-review-m1.md): sections 3 and 4, US-04, US-05 | [Task 02](tasks/02-architecture.md): [architecture](docs/design/architecture.md) | [Pull request 5](https://github.com/phnam05/vingrade/pull/5) |
| Kiên | [Task 01](tasks/01-review-m1.md): sections 5 and 7, US-01, US-02, US-18 | [Task 03](tasks/03-skeleton-and-ci.md): run the app and the checks | [Pull request 4](https://github.com/phnam05/vingrade/pull/4) |
| Huy | [Task 01](tasks/01-review-m1.md): US-06 to US-12, US-17 | [Task 04](tasks/04-test-strategy.md): [test strategy](docs/design/test-strategy.md) | [Pull request 6](https://github.com/phnam05/vingrade/pull/6) |
| Duy Anh | [Task 01](tasks/01-review-m1.md): sections 1, 2 and 8, US-13, US-19, US-20 | [Task 05](tasks/05-milestone-report.md): [report](docs/report-m1-m2.md) | [Pull request 7](https://github.com/phnam05/vingrade/pull/7) |

1. Read your part of [the requirements](docs/requirements/requirements.md) yourself, then follow task 01. Comment on [pull request 7](https://github.com/phnam05/vingrade/pull/7).
2. Do your M2 task. Comment on the pull request in the last column.
3. In each comment, say what you checked, what you found and how to fix it. Finding nothing is fine if you say what you checked.
4. Message Nam.

Your comments are your contribution to M1 and M2. On Jan 3, Nam updates the documents and the contribution statements from them.

**Not now:** pull requests 9 to 21 are the app's features, for January 11 and later. Start on them after January 4.

New to the project? Read [the project guide](docs/project-guide.md) first (5 minutes).

## Working with your AI agent

1. You can read everything and comment with any GitHub account. To change files, you also need to accept the GitHub invitation (check your email).
2. Read your part yourself first. The professor can ask anyone about any part.
3. Paste this into your coding agent, with your own name and task number:

   > Clone https://github.com/phnam05/vingrade, read AGENTS.md, and help me with task 01. My name is Long. Explain the task to me in simple words first, then show me your plan. Don't change anything until I approve it.

4. Run the checks in section 5 of your task yourself.
5. Write your comment on the pull request in your own words. Then message Nam.

**Not using a coding agent?** For tasks 01, 02, 04 and 05, give any AI chat your task file, `AGENTS.md` and the context files the task lists. Then comment on the pull request. Task 03 needs a coding agent or your own terminal.

## If you change files

For the January 2 reviews, a comment is enough. Use these steps when you want to correct something yourself:

```bash
git switch main
git pull
git switch -c <branch name from your task>
# work in small steps, and commit after each one
git add <files>
git commit -m "Say what changed"
git push -u origin <branch name>
```

Open a pull request on GitHub, paste in your check results, and ask the reviewer named in the task. **Never push to `main`.** Merge only after the reviewer approves.

Everyone adds to `docs/ai-log.md` and the files in `docs/contributions/`, so Git may report a conflict there. Keep both people's text, and never delete someone else's entry.

## Running the app

You need [uv](https://docs.astral.sh/uv/getting-started/installation/). It installs the right Python version for you.

```bash
uv sync --locked
uv run uvicorn vingrade.web.app:app --reload
```

Then open <http://127.0.0.1:8000/health>. You should see `{"status":"ok"}`. Press Ctrl+C to stop.

## Checking your code

Run these before you push. GitHub runs the same commands on every pull request.

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy src
uv run pytest --cov=vingrade --cov-fail-under=80
```

To correct the formatting automatically, run `uv run ruff format .`
