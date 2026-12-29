# Task 12: Check courses, graders and time limits (US-02)

| For | Deadline | Reviewer | Milestone |
|---|---|---|---|
| Long | Thu Jan 7, 23:59 | Kiên | M3 |

## 1. Goal

Confirm that an instructor can set up a course without a developer, and that graders and outsiders cannot change anything.

A first version exists on branch `feature/us-02-course-setup`, made by Nam with Claude Code so that nobody has to wait. **No teammate has checked it, so expect mistakes.** Your job is to try it, look for problems, fix something small yourself, and be able to explain the code.

## 2. Context files

| File | What to read | Why |
|---|---|---|
| `docs/requirements/requirements.md` | US-02, BR-15, the table in section 3 | What it must do |
| `docs/design/architecture.md` (branch `design/architecture`) | Sections 1 and 2 | Compare the design with the code |
| `src/vingrade/grading/courses.py` and `access.py` | Every line | The rules and the permission checks |
| `tests/test_us02_courses.py` | The permission table at the end | What is tested already |
| `AGENTS.md` | Rules | What your agent may and may not do |

## 3. Instructions

1. Get the branch, install, and start the app. It creates its own database in the folder `.devdb`.

   ```bash
   git fetch
   git switch feature/us-02-course-setup
   uv sync --locked
   uv run vingrade dev
   ```

2. In a second terminal, run `uv run vingrade create-instructor mai@example.com "Mai Tran"`, open the link and sign in.
3. Create a course and a session, add two graders, and remove one.
4. Compare the code with your architecture document: are the three layers respected? Note every difference.
5. Paste the prompt below.

Prompt to paste into your agent:

```text
Read AGENTS.md, tasks/12-course-setup.md and the context files it lists. My name is Long.
I am checking this feature and must be able to explain it. Do not edit any file yet.
Follow one request, adding a grader, from the page through web, grading and data to the database. Show me the files and lines.
Then look for a way for a grader, or an instructor of another course, to change this course.
If something is fine, say so. Do not invent a problem.
```

## 4. Limits

- Change only this feature. Write other ideas in the pull request.
- Never remove or weaken a test, a permission check or a rule to make something pass.
- Invented names only. No real student data, passwords or keys, in files or in prompts.
- A grader's submitted marks must survive when the grader is removed (BR-15).

## 5. Check the result

| Check | How | Expected result |
|---|---|---|
| Automatic checks | The commands in the README, "Checking your code" | All pass |
| Add a grader | Add a new email address with a name | A link is shown once, and the grader is "not activated" |
| Grader's view | Sign in as that grader in a private window | Only this session is shown, without setup forms |
| Remove | Remove the grader, then reload their window | "Not found" |
| Time limits | Enter `2:40`, then `abc` | The first is saved, the second is refused with an explanation |
| A test can fail | Change one rule in the code by hand, run the tests, then undo it | At least one test fails, then all pass again |

Mistakes the agent is likely to make here:
- Putting the permission check in the page or route instead of `grading`.
- Answering "not allowed" to an outsider, which reveals that the course exists.

## 6. Make sure you understand it

Answer these without AI. If you can't, read the code again or ask.

1. Why does an outsider get "not found", but a grader of the course "not allowed"?
2. What is the difference between a membership and a grader assignment?
3. What happens to an old password link when a grader joins a second course, and why?
4. What does the lock on the session prevent?

## 7. Hand back

- [ ] Every check in section 5 gives the expected result, and you ran it yourself
- [ ] Your corrections are on `feature/us-02-course-setup`, in small commits
- [ ] "Teammate's check" in `docs/ai-log.md` says what you checked and what you found, in your own words
- [ ] Your check results are in the pull request, and Kiên has been asked to look at your corrections
- [ ] Told Nam it is ready, and anything that is unfinished or uncertain
