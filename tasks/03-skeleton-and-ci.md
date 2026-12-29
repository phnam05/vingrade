# Task 03: check the project skeleton and CI

| For | Deadline | Reviewer | Milestone |
|---|---|---|---|
| Kiên | Sat Jan 2, 23:59 | Huy | M2 |

## 1. Goal

Confirm that the tiny app starts, and that the automatic checks on GitHub (linting, type checking and tests) really catch mistakes. M2 requires a working pipeline, and every later feature depends on it.

It is already written and merged, made by Nam with Claude Code. **No teammate has checked it, so expect mistakes.** You lead this area.

## 2. Context files

| File | What to read | Why |
|---|---|---|
| `pyproject.toml` and `.github/workflows/ci.yml` | Every line | The setup you are checking |
| `AGENTS.md` | Decided technology | Tools and folder layout |
| `docs/requirements/requirements.md` | NFR-10 and section 7 | What the checks must enforce |

## 3. Instructions

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. Get the project:

   ```bash
   git clone https://github.com/phnam05/vingrade
   cd vingrade
   ```

3. Follow the README exactly, as if you were new. Write down anything that does not work on your computer.
4. Paste the prompt below into your agent, and make sure you understand each part.
5. Run every check in section 5.
6. Write your results in a comment on [pull request 4](https://github.com/phnam05/vingrade/pull/4), as section 7 shows.

**Want to correct it yourself?** You need the GitHub invitation for this. Start a new branch from `main` called `review/m2-kien`, make your corrections, and open a new pull request. Otherwise your comment is enough, and Nam makes the change.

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
| CI passes | Look at the checks on [pull request 4](https://github.com/phnam05/vingrade/pull/4) | Green |
| **CI can fail** | Nam's agent broke a test on purpose in [pull request 8](https://github.com/phnam05/vingrade/pull/8). Open its commits and both CI runs | The run fails because of the broken test, then passes after the fix |

Add a screenshot of the checks on your own computer to your comment. A pipeline that never fails proves nothing.

Mistakes the agent is likely to make:
- Making CI skip or ignore a failing step (`|| true`, `continue-on-error`).
- Different commands in CI and in the README.
- Saying CI passes before it has run on GitHub.

## 6. Make sure you understand it

1. What is the difference between linting, type checking and testing?
2. What does `uv.lock` protect us from?
3. When does the pipeline run, and what happens if one step fails?

## 7. Hand back

- [ ] You ran every check in section 5 yourself
- [ ] You wrote a comment on [pull request 4](https://github.com/phnam05/vingrade/pull/4), using the form below
- [ ] You told Nam it is ready

The pull request is already merged, but you can still comment on it. Write in English or Vietnamese:

```text
Task and part:
What I checked:
What I found (quote the text, say what is wrong, suggest a fix):
What I am not sure about:
AI I used, and what it got wrong (or "none"):
```

Found nothing wrong? That is a valid result. Say exactly what you checked. Nam uses your comment for the contribution statement and the AI log, so write only what you really did.
