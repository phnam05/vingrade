# Task 03: check the project skeleton and prove that CI works

| For | Deadline | Reviewer | Milestone |
|---|---|---|---|
| Kiên | Sat Jan 2, 23:59 (earlier if you can: the first feature needs it) | Huy | M2 |

## 1. Goal

Confirm that the tiny app starts, and that the automatic checks on GitHub (linting, type checking and tests) really catch mistakes. M2 requires a working pipeline, and every later feature depends on it.

A first version already exists, made by Nam with Claude Code so that nobody has to wait. **It has not been checked by a teammate, so expect mistakes.** You lead this area, and the test that CI can fail is yours to do.

## 2. Context files

| File | What to read | Why |
|---|---|---|
| `pyproject.toml` and `.github/workflows/ci.yml` on branch `infra/skeleton-ci` | Every line | The first version you are checking |
| `AGENTS.md` | Decided technology | Tools and folder layout |
| `docs/requirements/requirements.md` | NFR-10 and section 7 | What the checks must enforce |

## 3. Instructions

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. Get the first version:

   ```bash
   git fetch
   git switch infra/skeleton-ci
   ```

3. Follow the README exactly, as if you were new. Correct anything that does not work on your computer.
4. Paste the prompt below into your agent, and make sure you understand each part.
5. Run every check in section 5, including the test that CI can fail.

```text
Read AGENTS.md, tasks/03-skeleton-and-ci.md, pyproject.toml, .github/workflows/ci.yml and README.md.
I am checking this setup and must be able to explain it. Do not edit any file yet.
Explain what each part does in simple words. Then list real problems: steps that could pass when they should
fail, differences between the README and CI, and permissions the workflow does not need.
If something is fine, do not invent a problem.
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

- [ ] Your corrections are on branch `infra/skeleton-ci`, in small commits
- [ ] You ran every check in section 5 yourself
- [ ] You completed the entry for this task in `docs/ai-log.md`, including what the first version got wrong
- [ ] You wrote your row in `docs/contributions/m2.md`, saying only what you really did
- [ ] You reviewed the pull request on GitHub: your check results in a comment, then **Approve** or **Request changes**
- [ ] Huy has looked at your corrections and screenshots
- [ ] You told Nam it is ready, and what is unfinished or uncertain
