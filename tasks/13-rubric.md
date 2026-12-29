# Task 13: Check the rubric and its lock (US-03)

| For | Deadline | Reviewer | Milestone |
|---|---|---|---|
| Long | Fri Jan 8, 23:59 | Kiên | M3 |

## 1. Goal

Confirm that an instructor can build a rubric without help, and that nobody can change points once grading has started. A changed rubric would silently change what earlier marks mean.

A first version exists on branch `feature/us-03-rubric`, made by Nam with Claude Code so that nobody has to wait. **No teammate has checked it, so expect mistakes.** Your job is to try it, look for problems, fix something small yourself, and be able to explain the code.

## 2. Context files

| File | What to read | Why |
|---|---|---|
| `docs/requirements/requirements.md` | US-03, BR-7 | What it must do |
| `src/vingrade/grading/rubrics.py` | Every line | The checks and the lock |
| `src/vingrade/web/rubric_routes.py` | `read_rubric` | How the form becomes a rubric |
| `tests/test_us03_rubric.py` | The scenarios | What is tested already |
| `AGENTS.md` | Rules | What your agent may and may not do |

## 3. Instructions

1. Get the branch, install, and start the app. It creates its own database in the folder `.devdb`.

   ```bash
   git fetch
   git switch feature/us-03-rubric
   uv sync --locked
   uv run vingrade dev
   ```

2. Create an instructor, a course and a session, then choose Rubric.
3. Build a rubric with three criteria. Make one mistake in each and save.
4. Decide whether "at least two levels" and "no two levels with the same points" are sensible. M1 does not ask for them.
5. Paste the prompt below.

Prompt to paste into your agent:

```text
Read AGENTS.md, tasks/13-rubric.md and the context files it lists. My name is Long.
I am checking this feature and must be able to explain it. Do not edit any file yet.
Explain in simple words how the app decides whether the rubric is locked, and what `structure` compares.
Then look for a way to change a score's meaning after grading has started.
If something is fine, say so. Do not invent a problem.
```

## 4. Limits

- Change only this feature. Write other ideas in the pull request.
- Never remove or weaken a test, a permission check or a rule to make something pass.
- Invented names only. No real student data, passwords or keys, in files or in prompts.
- Do not make the lock depend on something only the page hides.

## 5. Check the result

| Check | How | Expected result |
|---|---|---|
| Automatic checks | The commands in the README, "Checking your code" | All pass |
| Mistakes | Enter a level above the maximum | Not saved, the level is named, and your text is still there |
| Keyboard | Build one criterion without the mouse | Possible, and you always see where you are |
| Wording | Fix a spelling mistake | Graders see the new text |
| A test can fail | Change one rule in the code by hand, run the tests, then undo it | At least one test fails, then all pass again |

Mistakes the agent is likely to make here:
- Checking the lock only in JavaScript.
- Deleting and recreating the rubric when only the wording changed, which would disconnect the marks.

## 6. Make sure you understand it

Answer these without AI. If you can't, read the code again or ask.

1. Why does a draft lock the rubric, and not only a submitted mark?
2. Why are points `Decimal` and not `float`?
3. What would go wrong if two people saved a rubric and a first mark at the same moment, and what prevents it?

## 7. Hand back

- [ ] Every check in section 5 gives the expected result, and you ran it yourself
- [ ] Your corrections are on `feature/us-03-rubric`, in small commits
- [ ] "Teammate's check" in `docs/ai-log.md` says what you checked and what you found, in your own words
- [ ] Your check results are in the pull request, and Kiên has been asked to look at your corrections
- [ ] Told Nam it is ready, and anything that is unfinished or uncertain
