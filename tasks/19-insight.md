# Task 19: Check caution signs, history, progress and comparison (US-13 to US-16)

| For | Deadline | Reviewer | Milestone |
|---|---|---|---|
| Huy | Sun Jan 10, 23:59 | Kiên | M3 |

## 1. Goal

Confirm that these pages help the instructor to look again, that their numbers are right, and that they never show a mark too early.

A first version exists on branch `feature/us-13-16-insight`, made by Nam with Claude Code so that nobody has to wait. **No teammate has checked it, so expect mistakes.** Your job is to try it, look for problems, fix something small yourself, and be able to explain the code.

## 2. Context files

| File | What to read | Why |
|---|---|---|
| `docs/requirements/requirements.md` | BR-1, BR-5, BR-11, US-13 to US-16 | What it must do |
| `src/vingrade/grading/insight.py` | Every line | History, progress and comparison |
| `src/vingrade/grading/scoring.py` | `disagreement` | The limit for the caution sign |
| `tests/test_us13_us16_insight.py` | The tests named after scenarios | What is tested already |
| `AGENTS.md` | Rules | What your agent may and may not do |

## 3. Instructions

1. Get the branch, install, and start the app. It creates its own database in the folder `.devdb`.

   ```bash
   git fetch
   git switch feature/us-13-16-insight
   uv sync --locked
   uv run vingrade dev
   ```

2. Create a session with a rubric, 6 groups and two graders. Tasks 13 to 15 explain how.
3. Mark at least 5 groups as two graders, one of them stricter than the other. Open **Progress** and **Compare graders**.
4. **Without AI,** calculate the average and the distance from the panel average of both graders by hand or in a spreadsheet. Do they match the page?
5. **Without AI,** fill in the caution sign examples (C1 to C6) in `docs/design/test-strategy.md`, then add them to `test_disagreement`.
6. Paste the prompt below.

Prompt to paste into your agent:

```text
Read AGENTS.md, tasks/19-insight.md and the context files it lists. My name is Huy.
I am checking this feature and must be able to explain it. Do not edit any file yet.
Explain in simple words how the grader comparison chooses its groups, and what the spread means.
Then look for a number, sign or message on these pages that tells someone about a mark they may not see yet.
If something is fine, say so. Do not invent a problem.
```

## 4. Limits

- Change only this feature. Write other ideas in the pull request.
- Never remove or weaken a test, a permission check or a rule to make something pass.
- Invented names only. No real student data, passwords or keys, in files or in prompts.
- Do not change the 20% limit or the minimum of 5 groups. They are in M1.

## 5. Check the result

| Check | How | Expected result |
|---|---|---|
| Automatic checks | The commands in the README, "Checking your code" | All pass |
| Caution sign | Totals of 8 and 6, then 8 and 5.5, out of 10 | No sign, then a sign |
| Progress | Open the page as the instructor | Counts only, no scores |
| Comparison | Leave one group unmarked by one grader | That group is not used |
| History | Change a submitted mark | The old and the new scores, with name and time |
| A test can fail | Change one rule in the code by hand, run the tests, then undo it | At least one test fails, then all pass again |

Mistakes the agent is likely to make here:
- Using 20% or more instead of more than 20%.
- Forgetting that a difference also says something about hidden marks.

## 6. Make sure you understand it

Answer these without AI. If you can't, read the code again or ask.

1. Why does exactly 2 points out of 10 not show a sign?
2. Why are only shared groups compared?
3. An instructor also marks. Which parts of the history do they see before submitting?
4. What could make a grader look strict although they are fair?

## 7. Hand back

- [ ] Every check in section 5 gives the expected result, and you ran it yourself
- [ ] Your corrections are on `feature/us-13-16-insight`, in small commits
- [ ] "Teammate's check" in `docs/ai-log.md` says what you checked and what you found, in your own words
- [ ] Your check results are in the pull request, and Kiên has been asked to look at your corrections
- [ ] Told Nam it is ready, and anything that is unfinished or uncertain
