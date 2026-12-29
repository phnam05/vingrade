# Tasks

Everyone does task 01 first. Then do your own task.

Tasks 02 to 05 already have a first version on their own branch, made by Nam with Claude Code. **Your job is to check it, correct it, complete it and be able to explain it.** You approve the pull request; the reviewer in the table looks at your corrections.

| Task | For | Deadline (23:59) | Reviewer |
|---|---|---|---|
| [01 Review the M1 specification](01-review-m1.md) | Long, Huy, Kiên, Duy Anh | Thu Dec 31 | Nam |
| [02 Check the architecture and UML](02-architecture.md) | Long | Sat Jan 2 | Nam |
| [03 Check the skeleton and CI](03-skeleton-and-ci.md) | Kiên | Sat Jan 2 | Huy |
| [04 Complete the test strategy](04-test-strategy.md) | Huy | Sat Jan 2 | Kiên |
| [05 Complete the milestone report](05-milestone-report.md) | Duy Anh | Sun Jan 3 | Nam |

## Checking the features

Each feature has a first version on its own branch and a pull request. The owner checks it. **The pull requests build on each other, so merge them in the order of this table**, after pull request 4.

| Task | Owner (proposal) | Deadline (23:59) | Reviewer |
|---|---|---|---|
| [11 Check sign-in and accounts (US-01)](11-sign-in.md) | Kiên | Thu Jan 7 | Long |
| [12 Check courses, graders and time limits (US-02)](12-course-setup.md) | Long | Thu Jan 7 | Kiên |
| [13 Check the rubric and its lock (US-03)](13-rubric.md) | Long | Fri Jan 8 | Kiên |
| [14 Check group import and corrections (US-04, US-05)](14-groups.md) | Long | Fri Jan 8 | Duy Anh |
| [15 Check marking and independent grading (US-06, 07, 08, 11, 17)](15-marking.md) | Huy | Fri Jan 8 | Kiên |
| [16 Check finalising and reopening (US-09)](16-finalise.md) | Duy Anh | Sat Jan 9 | Huy |
| [17 Check feedback sheets and exports (US-10, US-12)](17-results.md) | Duy Anh | Sat Jan 9 | Long |
| [18 Check AI feedback drafts (US-18)](18-ai-feedback.md) | Nam | Sun Jan 10 | Huy |
| [19 Check caution signs, history, progress and comparison (US-13 to US-16)](19-insight.md) | Huy | Sun Jan 10 | Kiên |
| [20 Check the class summary and rubric suggestion (US-19, US-20)](20-ai-summary-and-rubric.md) | Nam | Sun Jan 10 | Long |
| [21 Check security and the release files (M4, M5)](21-security-and-release.md) | Kiên | Wed Jan 13 | Nam |

## What counts as finished

1. Every check in section 5 of the task gives the expected result, and **you** ran it, not only your agent.
2. You can answer the questions in section 6 without AI. Nam will ask you two or three of them, because the professor can ask anyone about any part.
3. `docs/ai-log.md` has your entry, including what the AI got wrong.
4. The pull request contains only the files your task allows, has your check results, and your reviewer knows about it.

**Stuck for more than an hour?** Message Nam with what you tried and the error. **Something looks wrong?** Hand it in anyway and say so. Never change a result to make it look right.

New tasks are made from [TEMPLATE.md](TEMPLATE.md).
