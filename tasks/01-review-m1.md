# Task 01: review the M1 specification

| For | Deadline | Reviewer | Milestone |
|---|---|---|---|
| Long, Huy, Kiên, Duy Anh | Sat Jan 2, 23:59 | Nam | M1 |

## 1. Goal

Find real problems in our requirements before we build from them. You also learn what the app does, and this is your contribution to M1. A mistake is cheap to fix now and expensive once there is code.

| Person | Your part of `requirements.md` | Branch |
|---|---|---|
| Long | Sections 3 and 4 (rules and functional requirements), US-04 and US-05 | `review/m1-long` |
| Huy | US-06 to US-12, and US-17 | `review/m1-huy` |
| Kiên | Section 5, section 7, US-01, US-02 and US-18 | `review/m1-kien` |
| Duy Anh | Sections 1, 2 and 8, US-13, US-19 and US-20 | `review/m1-duyanh` |

## 2. Context files

| File | What to read | Why |
|---|---|---|
| `docs/requirements/requirements.md` | Sections 1 to 3, then your part | Everything depends on the section 3 rules |
| `docs/project-guide.md` | Deadlines and marking | What the professor marks |

## 3. Instructions

1. Read your part yourself **before** using AI. Write down anything confusing.
2. Paste the prompt below into your agent.
3. Decide for each finding whether it is a real problem. Reject weak ones, and note why.
4. Write your findings in a comment on [pull request 7](https://github.com/phnam05/vingrade/pull/7), as section 7 shows. If a fix would change what the app does, write it as a question.

**Want to correct it yourself?** You need the GitHub invitation for this. Start a new branch from `main` with the branch name in the table above, make your corrections, and open a new pull request. Otherwise your comment is enough, and Nam makes the change.

```text
Read AGENTS.md and docs/requirements/requirements.md. I am reviewing this part: <your part>.
Do not edit any file yet.
List problems you find: contradictions with the section 3 rules or permission table, requirements
that cannot be tested, missing error cases, and mismatches between requirements and stories.
For each one give the ID, quote the exact text, explain the problem in simple words, and suggest a fix.
Separate definite mistakes from matters of opinion. If something is fine, do not invent a problem.
```

## 4. Limits

- If you change files, change only your part and the AI log.
- Do not change IDs, priorities or the project's scope. Propose it in your comment.
- Already decided: students do not sign in; export is a Must; the caution sign and change-history page are Shoulds; Canvas files and the timer are Musts; AI feedback drafts are a Must; the AI class summary and rubric suggestion are Shoulds; the AI never gives marks.

## 5. Check the result

| Check | How | Expected result |
|---|---|---|
| Findings are real | Find each quoted text in the file yourself | The quote exists, and the problem is really there |
| Only your part changed (if you changed files) | `git diff main` | No changes outside your part, contribution row and log |
| IDs are intact | Look for changed BR, FR, NFR or US numbers in the diff | None |
| Scenarios still work | Read each edited scenario aloud | It has Given, When and Then, and one clear result |

Mistakes the agent is likely to make:
- Quoting text that isn't in the file.
- Reporting something as missing when another section covers it.
- Adding new features instead of reviewing.

If you find no real mistakes, that is a valid result. Say what you checked.

## 6. Make sure you understand it

1. When can a grader see other graders' marks?
2. What happens if an instructor is also grading the group?
3. Pick one scenario in your part. How would you test it?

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
