# Technical-debt assessment

First version, 29 December 2026, made by Nam with Claude Code. **No teammate has checked it.** To be completed for M5.

| # | Debt | Why it matters | Size | Proposal |
|---|---|---|---|---|
| 1 | No teammate has reviewed the features | Nobody except the agent has read most of the code. This also breaks our Definition of Done | Large | Tasks 11 to 21, before anything is merged |
| 2 | Canvas files were never compared with real ones | Import and export may fail with a real file | Small | Compare the column names (tasks 14 and 17) |
| 3 | Gemini was never called | The adapter follows the documentation, but is not proven | Small | One trial with a key (task 18) |
| 4 | Docker files were never run | They were written on a computer without Docker | Small | Task 21 |
| 5 | CI does not run the browser tests, the full coverage of the rules or the scans | They are run by hand and can be forgotten | Small | Change the workflow. Needs a GitHub token with the right `workflow` |
| 6 | Each autosave of a submitted mark adds a history entry | A long comment can give many entries | Small | Combine entries of one person within a few minutes |
| 7 | No way to delete a course, an account or old data | Needed before real use | Medium | After the course project |
| 8 | One instructor for each course in the app | A second one can only be added in the database | Small | After the course project |
| 9 | The class summary is not stored | It is lost when the page is closed, and asking again uses the quota | Small | Store the newest one |

**What keeps the debt low:** three layers with one direction, checked types, every branch of the rules tested, and one place that decides who sees marks. Numbers on 29 December: 2,663 statements, 99% covered; 358 tests, and 8 more in a real browser.
