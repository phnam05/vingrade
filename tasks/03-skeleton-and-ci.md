# Task 03: project skeleton and CI

| For | Deadline | Reviewer | Milestone |
|---|---|---|---|
| Kiên | Sat Jan 2, 23:59 (earlier if you can: the first feature needs it) | Huy | M2 |

## 1. Goal

A tiny app that starts, and automatic checks on GitHub that run on every pull request: linting, type checking and tests. M2 requires a working pipeline, and every later feature depends on it.

## 2. Context files

| File | What to read | Why |
|---|---|---|
| `AGENTS.md` | Decided technology | Tools and folder layout |
| `docs/requirements/requirements.md` | NFR-10 and section 7 | What the checks must enforce |

## 3. Instructions

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. If GitHub later refuses your push because of the "workflow" scope, run `gh auth refresh -s workflow`.
3. Paste the prompt into your agent.
4. After it works, do the broken-check test in section 5.

```text
Read AGENTS.md and tasks/03-skeleton-and-ci.md. Show me your plan and wait for my approval.
Then create:
- pyproject.toml and uv.lock for Python 3.12, with FastAPI and an ASGI server, and Ruff, mypy (strict),
  pytest, pytest-cov and what FastAPI's test client needs as development dependencies
- src/vingrade/ with the packages web, grading and data, and one /health route returning {"status": "ok"}
- tests/ with a test for /health
- .github/workflows/ci.yml, run on pull requests and on pushes to main, with read-only permissions,
  running the same commands as section 5 of the task, including at least 80% line coverage
- the setup, run and check commands in README.md, replacing the "no code yet" text
Do not add a database, sign-in or Docker yet. Run every command and show me the real output.
```

## 4. Limits

- No database, sign-in or Docker. They come in later tasks.
- No passwords or keys in the workflow.
- Do not lower the coverage limit or switch off a rule to make a check pass.

## 5. Check the result

| Check | How | Expected result |
|---|---|---|
| Install | `uv sync --locked` | Finishes without errors |
| Linting | `uv run ruff check .` | "All checks passed!" |
| Formatting | `uv run ruff format --check .` | Files are already formatted |
| Types | `uv run mypy src` | "Success: no issues found" |
| Tests | `uv run pytest --cov=vingrade --cov-fail-under=80` | All pass, coverage 80% or more |
| App starts | Use the run command in the README, then open `/health` | `{"status":"ok"}` |
| CI passes | Look at the checks on your pull request | Green |
| **CI can fail** | Push a commit where the test expects the wrong value, look at the pull request, then undo it with a new commit | Red, then green again |

Take a screenshot of the red and the green result and add them to the pull request. A pipeline that never fails proves nothing.

Mistakes the agent is likely to make:
- Making CI skip or ignore a failing step (`|| true`, `continue-on-error`).
- Different commands in CI and in the README.
- Saying CI passes before it has run on GitHub.

## 6. Make sure you understand it

1. What is the difference between linting, type checking and testing?
2. What does `uv.lock` protect us from?
3. When does the pipeline run, and what happens if one step fails?

## 7. Hand back

- [ ] Work is on branch `infra/skeleton-ci`, in small commits
- [ ] You ran every check in section 5 yourself
- [ ] You added an entry to `docs/ai-log.md`, including what the agent got wrong
- [ ] You opened a pull request, pasted in your check results, and asked Huy to review
- [ ] You told Nam it is ready, and what is unfinished or uncertain
