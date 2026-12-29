# Task 05: check and complete the M1 and M2 report

| For | Deadline | Reviewer | Milestone |
|---|---|---|---|
| Duy Anh | Sun Jan 3, 23:59 | Nam | M1 and M2 |

Please tell Nam early if you can't do this in time, so that someone can take over.

## 1. Goal

Finish `docs/report-m1-m2.md`: a short summary of what we delivered, with links to the proof. A first version already exists, made by Nam with Claude Code so that nobody has to wait. **It has not been checked by a teammate, so expect mistakes.** It marks what is still missing with "TO DO".

The professor requires a report of up to 3 pages with each milestone. One report covers both here unless Nam tells you Canvas asks for two.

## 2. Context files

| File | What to read | Why |
|---|---|---|
| `docs/report-m1-m2.md` on branch `docs/report-m1-m2` | All of it | The first version you are completing |
| `docs/project-guide.md` | Deadlines and marking | What the report must show |
| `docs/requirements/requirements.md` | Sections 1 to 4 | M1 |
| `docs/design/` | Files from tasks 02 and 04 | M2. They arrive by Jan 2 |
| `docs/ai-log.md` | All entries | Evidence of checking |

## 3. Instructions

1. Get the first version:

   ```bash
   git fetch
   git switch docs/report-m1-m2
   ```
2. Check every statement against the files. Correct or delete what you can't prove.
3. When tasks 01 to 04 are merged, run `git merge origin/main` and replace every "TO DO" with what really happened.
4. Paste the prompt below into your agent, and correct what is really wrong.

```text
Read AGENTS.md, tasks/05-milestone-report.md, docs/report-m1-m2.md and the context files the task lists.
I am checking this report and must be able to explain it. Do not edit any file yet.
For each claim, name the file or pull request that proves it. List claims with no proof, and planned work
described as finished. Use only facts from the repository, and never fill in a "TO DO" with a guess.
```

## 4. Limits

- Change only the report, the AI log and your row in `docs/contributions/m2.md`.
- Do not write other people's contributions for them. Ask them to fill in their row.

## 5. Check the result

| Check | How | Expected result |
|---|---|---|
| Length | Print preview, or paste into Word | 3 pages or fewer |
| Links | Click every link on GitHub | Each one opens the right thing |
| Truth | Find the proof for each claim | Every claim has proof |
| Finished | Search for "TO DO" | None left on Jan 3 |

Mistakes the agent is likely to make:
- Describing planned work as finished.
- Saying "all tests pass" without a link to the CI result.
- Making up a mistake we caught.

## 6. Make sure you understand it

1. What does the app do, in two sentences?
2. What is one thing AI got wrong, and how did we notice?
3. What is the difference between M1 and M2?

## 7. Hand back

- [ ] Your corrections are on branch `docs/report-m1-m2`, in small commits
- [ ] You ran every check in section 5 yourself
- [ ] You completed the entry for this task in `docs/ai-log.md`, including what the first version got wrong
- [ ] You wrote your row in `docs/contributions/m2.md`, saying only what you really did
- [ ] You reviewed the pull request on GitHub: your check results in a comment, then **Approve** or **Request changes**
- [ ] Nam has looked at your corrections
- [ ] You told Nam it is ready, and what is unfinished or uncertain
