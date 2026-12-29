# Task 11: Check sign-in and accounts (US-01)

| For | Deadline | Reviewer | Milestone |
|---|---|---|---|
| Kiên | Thu Jan 7, 23:59 | Long | M3 |

## 1. Goal

Confirm that only the right person can use an account. Everything else in VinGrade trusts this part, so a mistake here opens every course.

A first version exists on branch `feature/us-01-sign-in`, made by Nam with Claude Code so that nobody has to wait. **No teammate has checked it, so expect mistakes.** Your job is to try it, look for problems, fix something small yourself, and be able to explain the code.

## 2. Context files

| File | What to read | Why |
|---|---|---|
| `docs/requirements/requirements.md` | US-01, FR-1, FR-17, FR-18, NFR-2 | What it must do |
| `src/vingrade/grading/accounts.py` | Every line | The rules |
| `src/vingrade/web/app.py` | `same_site`, `protect` | Protection against other websites |
| `tests/test_us01_accounts.py` | The scenarios | What is tested already |
| `AGENTS.md` | Rules | What your agent may and may not do |

## 3. Instructions

1. Get the branch, install, and start the app. It creates its own database in the folder `.devdb`.

   ```bash
   git fetch
   git switch feature/us-01-sign-in
   uv sync --locked
   uv run vingrade dev
   ```

2. In a second terminal, run `uv run vingrade create-instructor mai@example.com "Mai Tran"` and open the link it prints.
3. Use the app as a new instructor: activate, sign out, sign in, and enter a wrong password.
4. **Before using AI,** write down three ways you would try to get into someone else's account. Try each one.
5. Paste the prompt below and compare your agent's answers with your own list.

Prompt to paste into your agent:

```text
Read AGENTS.md, tasks/11-sign-in.md and the context files it lists. My name is Kiên.
I am checking this feature and must be able to explain it. Do not edit any file yet.
Explain in simple words how activation links, sign-in, the 15-minute lock and the cookie work.
Then try to find a way to sign in as someone else, to keep access after a password reset, or to learn which emails have accounts.
If something is fine, say so. Do not invent a problem.
```

## 4. Limits

- Change only this feature. Write other ideas in the pull request.
- Never remove or weaken a test, a permission check or a rule to make something pass.
- Invented names only. No real student data, passwords or keys, in files or in prompts.
- Do not weaken the password hash or the lock.

## 5. Check the result

| Check | How | Expected result |
|---|---|---|
| Automatic checks | The commands in the README, "Checking your code" | All pass |
| Activation | Open the link from `create-instructor`, choose a password, then open the same link again | The second time, the link is refused |
| Lock | Enter a wrong password five times, then the right one | Refused. After 15 minutes it works |
| Sign out | Sign out, then press the browser's Back button | No course information is shown |
| A test can fail | Change one rule in the code by hand, run the tests, then undo it | At least one test fails, then all pass again |

Mistakes the agent is likely to make here:
- Saying a link is safe because it is long, without checking that it expires and works only once.
- Suggesting an error message that says whether an email address exists.

## 6. Make sure you understand it

Answer these without AI. If you can't, read the code again or ask.

1. Why does the database store only a hash of a link and not the link itself?
2. Why does a wrong email give the same message as a wrong password?
3. Why can an instructor not reset the password of a grader who also works in another instructor's course?
4. What stops another website from sending a form to VinGrade in your name?

## 7. Hand back

- [ ] Every check in section 5 gives the expected result, and you ran it yourself
- [ ] Your corrections are on `feature/us-01-sign-in`, in small commits
- [ ] "Teammate's check" in `docs/ai-log.md` says what you checked and what you found, in your own words
- [ ] Your check results are in the pull request, and Long has been asked to look at your corrections
- [ ] Told Nam it is ready, and anything that is unfinished or uncertain
