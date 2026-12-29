# Task 15: Check marking and independent grading (US-06, 07, 08, 11, 17)

| For | Deadline | Reviewer | Milestone |
|---|---|---|---|
| Huy | Fri Jan 8, 23:59 | Kiên | M3 |

## 1. Goal

Confirm that a grader never loses work and never sees another mark too early. You graded with the prototype, so you know best what goes wrong in a real session.

A first version exists on branch `feature/us-06-08-marking`, made by Nam with Claude Code so that nobody has to wait. **No teammate has checked it, so expect mistakes.** Your job is to try it, look for problems, fix something small yourself, and be able to explain the code.

## 2. Context files

| File | What to read | Why |
|---|---|---|
| `docs/requirements/requirements.md` | BR-1 to BR-4, US-06 to US-08, US-11, US-17 | What it must do |
| `src/vingrade/grading/access.py` | `may_see_marks` | The one rule that hides marks |
| `src/vingrade/grading/marking.py` and `scoring.py` | Every line | Saving, history, totals |
| `tests/test_us06_marking.py`, `tests/test_scoring.py` and `tests/browser/` | The scenarios | What is tested already |
| `AGENTS.md` | Rules | What your agent may and may not do |

## 3. Instructions

1. Get the branch, install, and start the app. It creates its own database in the folder `.devdb`.

   ```bash
   git fetch
   git switch feature/us-06-08-marking
   uv sync --locked
   uv run vingrade dev
   ```

2. Create an instructor, a course, a session with a rubric and groups, and two graders.
3. Mark one group as two graders, in two different browsers (or one private window).
4. **Without AI,** fill in the worked examples in section 5 of `docs/design/test-strategy.md`, then add your numbers to `tests/test_scoring.py`. Do your results agree with the app?
5. Compare the page with the prototype: what was faster or clearer there?
6. Paste the prompt below.

Prompt to paste into your agent:

```text
Read AGENTS.md, tasks/15-marking.md and the context files it lists. My name is Huy.
I am checking this feature and must be able to explain it. Do not edit any file yet.
Explain `may_see_marks` in simple words, and show me every place that uses it.
Then look for any page, message, count or file that tells a grader something about another mark before they submit.
If something is fine, say so. Do not invent a problem.
```

## 4. Limits

- Change only this feature. Write other ideas in the pull request.
- Never remove or weaken a test, a permission check or a rule to make something pass.
- Invented names only. No real student data, passwords or keys, in files or in prompts.
- Do not change how averages are rounded without asking Nam (BR-4).

## 5. Check the result

| Check | How | Expected result |
|---|---|---|
| Automatic checks | The commands in the README, "Checking your code" | All pass |
| Hidden marks | Submit as grader 1, then open the group as grader 2 | Only "1 mark has been submitted" |
| After submitting | Submit as grader 2 | Both marks and the average |
| Lost connection | Switch off Wi-Fi, type a comment, wait 30 seconds, switch it on | The status line warns you, then says Saved. Reload: the text is there |
| Browser tests | `uv run playwright install chromium`, then `uv run pytest -m browser` | All pass, in about 2 minutes |
| A test can fail | Change one rule in the code by hand, run the tests, then undo it | At least one test fails, then all pass again |

Mistakes the agent is likely to make here:
- Hiding marks with CSS or JavaScript while the server still sends them.
- Rounding each criterion before adding, which can change the total.

## 6. Make sure you understand it

Answer these without AI. If you can't, read the code again or ask.

1. What does the server send to a grader who has not submitted? Check it in the browser's developer tools.
2. Why are averages kept as fractions?
3. What happens to the mark if saving the history entry fails?
4. A grader changes a submitted mark after seeing the others. Is that allowed? What does the instructor see?

## 7. Hand back

- [ ] Every check in section 5 gives the expected result, and you ran it yourself
- [ ] Your corrections are on `feature/us-06-08-marking`, in small commits
- [ ] "Teammate's check" in `docs/ai-log.md` says what you checked and what you found, in your own words
- [ ] Your check results are in the pull request, and Kiên has been asked to look at your corrections
- [ ] Told Nam it is ready, and anything that is unfinished or uncertain
