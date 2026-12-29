# Task 05: check the M1 and M2 report

| For | Deadline | Reviewer | Milestone |
|---|---|---|---|
| Duy Anh | Sat Jan 2, 23:59 | Nam | M1 and M2 |

Please tell Nam early if you can't do this in time, so that someone can take over.

## 1. Goal

Make sure `docs/report-m1-m2.md` is true: a short summary of what we delivered, with links to the proof. It is already written and merged, made by Nam with Claude Code. **No teammate has checked it, so expect mistakes.** It says that no teammate has reviewed the work yet. Nam updates that part on Jan 3, after everyone's comments.

The professor requires a report of up to 3 pages with each milestone. One report covers both here unless Nam tells you Canvas asks for two.

## 2. Context files

| File | What to read | Why |
|---|---|---|
| `docs/report-m1-m2.md` | All of it | The report you are checking |
| `docs/project-guide.md` | Deadlines and marking | What the report must show |
| `docs/requirements/requirements.md` | Sections 1 to 4 | M1 |
| `docs/design/` | Architecture and test strategy | M2 |
| `docs/ai-log.md` | All entries | Evidence of checking |

## 3. Instructions

1. Read the report yourself. Write down anything you don't understand.
2. Check every statement against the files, and click every link. Write down what is wrong or has no proof.
3. Paste the prompt below into your agent. Decide yourself which of its findings are real.
4. Write your findings in a comment on [pull request 7](https://github.com/phnam05/vingrade/pull/7), as section 7 shows.

**Want to correct it yourself?** You need the GitHub invitation for this. Start a new branch from `main` called `review/m2-duyanh`, make your corrections, and open a new pull request. Otherwise your comment is enough, and Nam makes the change.

```text
Read AGENTS.md, tasks/05-milestone-report.md, docs/report-m1-m2.md and the context files the task lists.
I am checking this report and must be able to explain it. Do not edit any file yet.
For each claim, name the file or pull request that proves it. List claims with no proof, and planned work
described as finished. Use only facts from the repository.
```

## 4. Limits

- If you change files, change only the report and the AI log.

## 5. Check the result

| Check | How | Expected result |
|---|---|---|
| Length | Print preview, or paste into Word | 3 pages or fewer |
| Links | Click every link on GitHub | Each one opens the right thing |
| Truth | Find the proof for each claim | Every claim has proof |

Mistakes the agent is likely to make:
- Describing planned work as finished.
- Saying "all tests pass" without a link to the CI result.
- Making up a mistake we caught.

## 6. Make sure you understand it

1. What does the app do, in two sentences?
2. What is one thing AI got wrong, and how did we notice?
3. What is the difference between M1 and M2?

## 7. Hand back

- [ ] You ran every check in section 5 yourself
- [ ] You wrote a comment on [pull request 7](https://github.com/phnam05/vingrade/pull/7), using the form below
- [ ] You told Nam it is ready

The pull request is already merged, but you can still comment on it. Write in English or Vietnamese:

```text
Task and part:
What I checked:
What I found (quote the text, say what is wrong, suggest a fix):
What I am not sure about:
AI I used, and what it got wrong (or "none"):
```

Found nothing wrong? That is a valid result. Say exactly what you checked. Nam uses your comment for the contribution statement and the AI log, so write only what you really did.
