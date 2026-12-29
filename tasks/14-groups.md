# Task 14: Check group import and corrections (US-04, US-05)

| For | Deadline | Reviewer | Milestone |
|---|---|---|---|
| Long | Fri Jan 8, 23:59 | Duy Anh | M3 |

## 1. Goal

Confirm that a group list, also one from Canvas, comes in complete or not at all, and that corrections never damage existing marks.

A first version exists on branch `feature/us-04-05-groups`, made by Nam with Claude Code so that nobody has to wait. **No teammate has checked it, so expect mistakes.** Your job is to try it, look for problems, fix something small yourself, and be able to explain the code.

## 2. Context files

| File | What to read | Why |
|---|---|---|
| `docs/requirements/requirements.md` | US-04, US-05, BR-8 | What it must do |
| `src/vingrade/grading/group_import.py` | Every line | How a file is read |
| `src/vingrade/grading/groups.py` | `require_no_marks` and the functions that use it | How marks are protected |
| `tests/test_us04_import.py` and `tests/test_us05_groups.py` | The scenarios | What is tested already |
| `AGENTS.md` | Rules | What your agent may and may not do |

## 3. Instructions

1. Get the branch, install, and start the app. It creates its own database in the folder `.devdb`.

   ```bash
   git fetch
   git switch feature/us-04-05-groups
   uv sync --locked
   uv run vingrade dev
   ```

2. Create an instructor, a course and a session, then choose Groups.
3. Make your own CSV file in Excel or Google Sheets with **invented** names and import it. Then put three different mistakes in it.
4. **If you can get one, compare with a real Canvas group export.** Remove all student data first, so that only the column names are left. The current column names are our best knowledge, not checked.
5. Paste the prompt below.

Prompt to paste into your agent:

```text
Read AGENTS.md, tasks/14-groups.md and the context files it lists. My name is Long.
I am checking this feature and must be able to explain it. Do not edit any file yet.
Explain how the file is read and why nothing is saved when one row is wrong.
Then list files that a real instructor could have and that this code would read wrongly.
If something is fine, say so. Do not invent a problem.
```

## 4. Limits

- Change only this feature. Write other ideas in the pull request.
- Never remove or weaken a test, a permission check or a rule to make something pass.
- Invented names only. No real student data, passwords or keys, in files or in prompts.
- Never put a real class list into the app, a test, a prompt or the repository, not even for a minute.

## 5. Check the result

| Check | How | Expected result |
|---|---|---|
| Automatic checks | The commands in the README, "Checking your code" | All pass |
| Your own file | Import it | The preview shows the right numbers, and nothing is saved before you confirm |
| Mistakes | Leave out one group, repeat one student, rename a column | Every mistake is listed with its row |
| Vietnamese names | Use names with accents, saved by Excel as "CSV UTF-8" | Shown correctly |
| Order | Move a group up | Graders see the new order after reloading |
| A test can fail | Change one rule in the code by hand, run the tests, then undo it | At least one test fails, then all pass again |

Mistakes the agent is likely to make here:
- Matching students only by name, although two people can have the same name.
- Saving the good rows and skipping the bad ones.

## 6. Make sure you understand it

Answer these without AI. If you can't, read the code again or ask.

1. Why does the app check the file a second time when you confirm?
2. Why can you add a student to a marked group, but not remove one?
3. Two students have the same name. When does the app accept that?
4. What does Canvas put in the file for a student without a group, and what does the app do with them? How sure are we?

## 7. Hand back

- [ ] Every check in section 5 gives the expected result, and you ran it yourself
- [ ] Your corrections are on `feature/us-04-05-groups`, in small commits
- [ ] "Teammate's check" in `docs/ai-log.md` says what you checked and what you found, in your own words
- [ ] Your check results are in the pull request, and Duy Anh has been asked to look at your corrections
- [ ] Told Nam it is ready, and anything that is unfinished or uncertain
