# Task 16: Check finalising and reopening (US-09)

| For | Deadline | Reviewer | Milestone |
|---|---|---|---|
| Duy Anh | Sat Jan 9, 23:59 | Huy | M3 |

## 1. Goal

Confirm that every group gets one official result, that nobody can change marks behind it, and that every change to it leaves a trace.

A first version exists on branch `feature/us-09-finalise`, made by Nam with Claude Code so that nobody has to wait. **No teammate has checked it, so expect mistakes.** Your job is to try it, look for problems, fix something small yourself, and be able to explain the code.

## 2. Context files

| File | What to read | Why |
|---|---|---|
| `docs/requirements/requirements.md` | BR-6, BR-9, BR-15, US-09 | What it must do |
| `src/vingrade/grading/results.py` | `finalise` and `reopen` | The rules |
| `src/vingrade/web/result_routes.py` | Every line | The page |
| `tests/test_us09_finalise.py` | The first four tests | The scenarios of US-09 |
| `AGENTS.md` | Rules | What your agent may and may not do |

## 3. Instructions

1. Get the branch, install, and start the app. It creates its own database in the folder `.devdb`.

   ```bash
   git fetch
   git switch feature/us-09-finalise
   uv sync --locked
   uv run vingrade dev
   ```

2. Create a session with a rubric, one group and two graders, and mark the group as both graders. Task 15 explains how.
3. Finalise one group with the average and another with your own scores.
4. Try to finalise a group while one grader has not submitted. Choose Cancel once, then continue.
5. Reopen a group, change a mark as a grader, and finalise it again.
6. Paste the prompt below.

Prompt to paste into your agent:

```text
Read AGENTS.md, tasks/16-finalise.md and the context files it lists. My name is Duy Anh.
I am checking this feature and must be able to explain it. Do not edit any file yet.
Explain `finalise` step by step in simple words, and say which rule (BR) each step belongs to.
Then look for a way to change a mark, a final score or a comment of a finalised group without reopening it.
If something is fine, say so. Do not invent a problem.
```

## 4. Limits

- Change only this feature. Write other ideas in the pull request.
- Never remove or weaken a test, a permission check or a rule to make something pass.
- Invented names only. No real student data, passwords or keys, in files or in prompts.
- The app must never change a grader's own mark when an instructor enters other scores.

## 5. Check the result

| Check | How | Expected result |
|---|---|---|
| Automatic checks | The commands in the README, "Checking your code" | All pass |
| Average | Finalise with the average | The final mark equals the average |
| Own scores | Enter other scores without a reason | The app asks for a reason |
| Locked | As a grader, open a finalised group | The form is grey and cannot be used |
| Reopen | Reopen with a reason | Graders can change their marks again |
| A test can fail | Change one rule in the code by hand, run the tests, then undo it | At least one test fails, then all pass again |

Mistakes the agent is likely to make here:
- Storing the rounded average, so that the exact mark is lost.
- Checking for missing marks only in the page, not on the server.

## 6. Make sure you understand it

Answer these without AI. If you can't, read the code again or ask.

1. Where is the final mark stored when the instructor accepts the average? Why there?
2. What happens if a grader changes a mark while the instructor is reading the page?
3. Can an instructor who also marks finalise before submitting? Why?
4. What does the history show after finalising, reopening and finalising again?

## 7. Hand back

- [ ] Every check in section 5 gives the expected result, and you ran it yourself
- [ ] Your corrections are on `feature/us-09-finalise`, in small commits
- [ ] "Teammate's check" in `docs/ai-log.md` says what you checked and what you found, in your own words
- [ ] Your check results are in the pull request, and Huy has been asked to look at your corrections
- [ ] Told Nam it is ready, and anything that is unfinished or uncertain
