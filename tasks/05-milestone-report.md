# Task 05: M1 and M2 milestone report

| For | Deadline | Reviewer | Milestone |
|---|---|---|---|
| Duy Anh | Sun Jan 3, 23:59 | Nam | M1 and M2 |

Please tell Nam early if you can't do this in time, so that someone can take over.

## 1. Goal

Create `docs/report-m1-m2.md`: a short summary of what we delivered, with links to the proof. The professor requires a report of up to 3 pages with each milestone. One report covers both here unless Nam tells you Canvas asks for two.

## 2. Context files

| File | What to read | Why |
|---|---|---|
| `docs/project-guide.md` | Deadlines and marking | What the report must show |
| `docs/requirements/requirements.md` | Sections 1 to 4 | M1 |
| `docs/design/` | Files from tasks 02 and 04 | M2. They arrive by Jan 2 |
| `docs/ai-log.md` | All entries | Evidence of checking |

## 3. Instructions

1. Start with the M1 part. Add M2 after tasks 02 to 04 are merged, then run `git pull` on `main`.
2. Paste the prompt into your agent.
3. Check every statement against the files. Delete what you can't prove.

```text
Read AGENTS.md, tasks/05-milestone-report.md and the context files it lists.
Show me an outline first and wait for my approval. Then write docs/report-m1-m2.md, at most 1,200 words:
what the system is, what M1 delivered, what M2 delivered, how we checked AI output, what was wrong and
how we fixed it, and what comes next. Link every claim to a file or pull request in this repository.
Use only facts from the repository. Where something is missing, write "TO DO" and do not make it up.
```

## 4. Limits

- Change only the report and the AI log.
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

- [ ] Work is on branch `docs/report-m1-m2`, in small commits
- [ ] You ran every check in section 5 yourself
- [ ] You added an entry to `docs/ai-log.md`, including what the agent got wrong
- [ ] You opened a pull request, pasted in your check results, and asked Nam to review
- [ ] You told Nam it is ready, and what is unfinished or uncertain
