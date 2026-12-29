# Task 21: Check security and the release files (M4, M5)

| For | Deadline | Reviewer | Milestone |
|---|---|---|---|
| Kiên | Wed Jan 13, 23:59 | Nam | M4 and M5 |

## 1. Goal

Have a security review that a person really did, and an app that starts in Docker.

A first version exists on branch `release/m4-m5-prep`, made by Nam with Claude Code so that nobody has to wait. **No teammate has checked it, so expect mistakes.** Your job is to try it, look for problems, fix something small yourself, and be able to explain the code.

## 2. Context files

| File | What to read | Why |
|---|---|---|
| `docs/security/sast.md` | Every row | Results of the scans |
| `docs/security/threat-model.md` | Every row | What can go wrong |
| `Dockerfile` and `compose.yaml` | Every line | The release |
| `docs/audit.md` and `docs/technical-debt.md` | The rows with TO DO | Needed for M5 |
| `AGENTS.md` | Rules | What your agent may and may not do |

## 3. Instructions

1. Get the branch, install, and start the app. It creates its own database in the folder `.devdb`.

   ```bash
   git fetch
   git switch release/m4-m5-prep
   uv sync --locked
   uv run vingrade dev
   ```

2. Add the invented course with `uv run vingrade demo`, in a second terminal.
3. Run the four scans in `docs/security/sast.md` yourself. Do you get the same results?
4. For each finding, open the code and decide **without AI** whether the judgement is right. Put your name in the last column.
5. Read `src/vingrade/grading/accounts.py` and `src/vingrade/web/account_routes.py` completely, and fill in your row under Review by people.
6. Install Docker Desktop and run the two commands in the README, under With Docker. Correct what does not work.
7. In the threat model, add at least one thing that happened to you with an agent.
8. Paste the prompt below.

Prompt to paste into your agent:

```text
Read AGENTS.md, tasks/21-security-and-release.md and the context files it lists. My name is Kiên.
I am checking this feature and must be able to explain it. Do not edit any file yet.
Explain the first table of the threat model to me with one example for each row.
Then look for a threat that is missing, and for a sentence that claims more than the code or the log shows.
If something is fine, say so. Do not invent a problem.
```

## 4. Limits

- Change only this feature. Write other ideas in the pull request.
- Never remove or weaken a test, a permission check or a rule to make something pass.
- Invented names only. No real student data, passwords or keys, in files or in prompts.
- Do not put the app on a public server. Nam decides about deployment first.
- Never write that you reviewed something that you did not read.

## 5. Check the result

| Check | How | Expected result |
|---|---|---|
| Automatic checks | The commands in the README, "Checking your code" | All pass |
| Scans | The commands in `sast.md` | The same findings, or an explanation |
| Docker | `docker compose up --build`, then open <http://127.0.0.1:8000> | The sign-in page |
| Demo data | `docker compose exec app vingrade demo` | Four passwords, and you can sign in |
| Speed | `uv run python tests/load/run.py` | 95% of all requests within 500 ms |
| A test can fail | Change one rule in the code by hand, run the tests, then undo it | At least one test fails, then all pass again |

Mistakes the agent is likely to make here:
- Calling a finding a false alarm without opening the code.
- Running the container as the user root.

## 6. Make sure you understand it

Answer these without AI. If you can't, read the code again or ask.

1. Which threat in our own way of working worries you most? Why?
2. Why does the app not write an access log?
3. What happens to the data when you run `docker compose down`, and when you add `-v`?
4. Why did the scanners find nothing serious, although there were real problems?

## 7. Hand back

- [ ] Every check in section 5 gives the expected result, and you ran it yourself
- [ ] Your corrections are on `release/m4-m5-prep`, in small commits
- [ ] "Teammate's check" in `docs/ai-log.md` says what you checked and what you found, in your own words
- [ ] Your check results are in the pull request, and Nam has been asked to look at your corrections
- [ ] Told Nam it is ready, and anything that is unfinished or uncertain
