# Task 17: Check feedback sheets and exports (US-10, US-12)

| For | Deadline | Reviewer | Milestone |
|---|---|---|---|
| Duy Anh | Sat Jan 9, 23:59 | Long | M3 |

## 1. Goal

Confirm that students get the right mark and never learn who graded them, and that the file for Canvas puts each mark next to the right student.

A first version exists on branch `feature/us-10-12-results`, made by Nam with Claude Code so that nobody has to wait. **No teammate has checked it, so expect mistakes.** Your job is to try it, look for problems, fix something small yourself, and be able to explain the code.

## 2. Context files

| File | What to read | Why |
|---|---|---|
| `docs/requirements/requirements.md` | BR-8, BR-10, US-10, US-12 | What it must do |
| `src/vingrade/grading/exports.py` | Every line | Sheets and the list of marks |
| `src/vingrade/grading/canvas_export.py` | `match` and `plan_export` | How students are found |
| `tests/test_us10_us12_results.py` | The tests named after scenarios | What is tested already |
| `AGENTS.md` | Rules | What your agent may and may not do |

## 3. Instructions

1. Get the branch, install, and start the app. It creates its own database in the folder `.devdb`.

   ```bash
   git fetch
   git switch feature/us-10-12-results
   uv sync --locked
   uv run vingrade dev
   ```

2. Create a session with a rubric, three groups and one grader, and mark the groups. Tasks 14 to 16 explain how.
3. Finalise two groups and leave one open. Open **Results and export** and download everything.
4. Open a feedback sheet and print it to PDF. Would you like to get this as a student? Write down what you would change.
5. Make a small gradebook file with invented names, and include one student who is in no group. The first test for Canvas in `tests/test_us10_us12_results.py` shows the columns.
6. **Compare the columns with a real Canvas export.** The agent knows them only from memory and from the prototype. Ask someone who has a Canvas course with a gradebook to read you the column names. **Do not copy the file: it holds real students.**
7. Paste the prompt below.

Prompt to paste into your agent:

```text
Read AGENTS.md, tasks/17-results.md and the context files it lists. My name is Duy Anh.
I am checking this feature and must be able to explain it. Do not edit any file yet.
Explain in simple words how a student in the Canvas file is matched with a student in VinGrade.
Then try to find a case where a mark goes to the wrong student, or where a student loses a mark without a message.
If something is fine, say so. Do not invent a problem.
```

## 4. Limits

- Change only this feature. Write other ideas in the pull request.
- Never remove or weaken a test, a permission check or a rule to make something pass.
- Invented names only. No real student data, passwords or keys, in files or in prompts.
- Never use a real gradebook, not even on your own laptop. Use invented names.
- A wrong match is worse than no match. Do not make the matching guess more.

## 5. Check the result

| Check | How | Expected result |
|---|---|---|
| Automatic checks | The commands in the README, "Checking your code" | All pass |
| Sheet | Download the sheet of a finalised group | Mark, scores and comment, and no grader's name |
| Not ready | Download all sheets | The open group is listed in `Not ready.txt` |
| Unknown student | Check a gradebook with an extra student | The page names the student, and their mark is blank |
| Two with one name | Give two students the same name and no ID | Both stay blank and are named |
| A test can fail | Change one rule in the code by hand, run the tests, then undo it | At least one test fails, then all pass again |

Mistakes the agent is likely to make here:
- Matching by name when the IDs are different.
- Adding up rounded scores instead of rounding the exact total.

## 6. Make sure you understand it

Answer these without AI. If you can't, read the code again or ask.

1. Why does a sheet have a note about rounding? Give an example.
2. In which order are ID and name used, and why?
3. What happens to a student whose group is not finalised?
4. Why does the list of marks put an apostrophe before a name that starts with `=`?

## 7. Hand back

- [ ] Every check in section 5 gives the expected result, and you ran it yourself
- [ ] Your corrections are on `feature/us-10-12-results`, in small commits
- [ ] "Teammate's check" in `docs/ai-log.md` says what you checked and what you found, in your own words
- [ ] Your check results are in the pull request, and Long has been asked to look at your corrections
- [ ] Told Nam it is ready, and anything that is unfinished or uncertain
