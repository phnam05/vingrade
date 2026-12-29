# Milestone report: M3, agentic delivery

COMP5320 Advanced Software Engineering, Track A · First version, 29 December 2026, made by Nam with Claude Code. **No teammate has checked it.** Replace every "TO DO" before submitting.

## 1. What M3 delivers

| Required item | What we have | Where |
|---|---|---|
| `AGENTS.md` | Decided technology, ten rules, and how an agent should help a teammate | [AGENTS.md](../AGENTS.md) |
| Scoped subagent | `permission-reviewer` looks for ways to see or change marks without permission. It can only read and search | [Subagent](../.claude/agents/permission-reviewer.md) |
| Custom skill | `verify-story`: six steps for checking a story, with a script that breaks a rule on purpose | [Skill](../.claude/skills/verify-story/SKILL.md) |
| Features delivered by agents | A first version of all 20 user stories, in 10 pull requests | Section 2 |
| Verification evidence | Tests, deliberate mistakes, reviews by the subagent, and trials in a browser | Sections 3 and 4, and [the AI log](ai-log.md) |

**Not done yet:** all code was written by Claude Code, directed by Nam. The first versions were made in one day so that the team has time to check them. Until the reviews below are filled in, this milestone is not finished.

## 2. The features

| Stories | What it does | Pull request | Checked by |
|---|---|---|---|
| US-01 | Accounts, sign-in, password links | [9](https://github.com/phnam05/vingrade/pull/9) | TO DO (Kiên) |
| US-02 | Courses, sessions, graders, time limits | [11](https://github.com/phnam05/vingrade/pull/11) | TO DO (Long) |
| US-03 | Rubric, locked after the first mark | [12](https://github.com/phnam05/vingrade/pull/12) | TO DO (Long) |
| US-04, 05 | Import groups from a file, and correct them | [13](https://github.com/phnam05/vingrade/pull/13) | TO DO (Long) |
| US-06, 07, 08, 11, 17 | Marking, hidden marks, averages, history, timer | [14](https://github.com/phnam05/vingrade/pull/14) | TO DO (Huy) |
| US-09 | Finalise and reopen a result | [15](https://github.com/phnam05/vingrade/pull/15) | TO DO (Duy Anh) |
| US-10, 12 | Feedback sheets, list of marks, file for Canvas | [16](https://github.com/phnam05/vingrade/pull/16) | TO DO (Duy Anh) |
| US-18 | Graders' notes become a feedback draft (AI) | [17](https://github.com/phnam05/vingrade/pull/17) | TO DO (Nam) |
| US-13 to 16 | Caution signs, history, progress, comparison | [18](https://github.com/phnam05/vingrade/pull/18) | TO DO (Huy) |
| US-19, 20 | Class summary and rubric suggestion (AI) | [19](https://github.com/phnam05/vingrade/pull/19) | TO DO (Nam) |

## 3. How each feature was checked

1. **Specify.** The agent got the story, its rules and its scenarios from M1, and the design from M2.
2. **Generate.** Code in three layers, with tests for the scenarios and for each kind of user.
3. **Verify.** Linting, types, tests, deliberate mistakes, a trial in a real browser, and CI on GitHub. The subagent reviewed sign-in, then everything up to marking, then everything up to the insight pages.
4. **Refine.** Each real problem got a test and a correction. The AI log has one entry for each pull request.

| Evidence | Result on 29 December 2026 |
|---|---|
| Automated tests | 358 passed with a real PostgreSQL database, and 8 more in a real browser |
| Coverage | 99% of all statements, and every branch of the grading rules |
| Deliberate mistakes | 67 made. 61 were noticed at once, 4 showed a missing test, and 2 were harmless because the same check runs twice |
| Findings of the subagent | 15. 13 are corrected, one was kept as intended, and one needs a decision by the team |
| CI | Green on all pull requests in section 2 |

These numbers include the preparation for M4 in [pull request 20](https://github.com/phnam05/vingrade/pull/20).

## 4. Where the agent was wrong

| What was wrong | How it was noticed | What changed |
|---|---|---|
| The final mark was hidden from instructors who also mark, although M1 allows it. **The agent's own test confirmed the mistake** | Comparing the page with section 3 of M1 again | Code and test now follow M1 |
| On a shared computer, an open page of one grader could be saved under the name of the next one | Subagent. All tests had passed | Each page says whose mark it is, and the server refuses it for anyone else |
| The Canvas file could give a mark to the wrong student when two names are almost the same | Subagent | Unclear matches get no mark and are listed |
| Times in the history were seven hours wrong | A test | Times are converted before they are shown |
| An error in the browser was blamed on the development server. The start command was changed for nothing | The error came back, so the agent tested its claim | Change undone. The cause was a process left over from its own test |

**What we learned:** passing tests written by the same agent are weak evidence. A second reader with one narrow question found problems that all tests had missed.

**Found by teammates:** TO DO: at least one mistake from each person's check, with a link.

## 5. Differences from the design

- The sentences and notes of an AI draft are stored together with the draft, not in tables of their own. They are always read together.
- An instructor can add or remove a single student. This was missing in M1 and was added in version 1.4.

## 6. Known gaps

- Gemini was never called, because we have no key yet. The AI features were tested with a pretend service, and the quality goal NFR-12 is not measured.
- The Canvas files were never compared with real ones.
- One instructor who also marks can see a final mark, reopen the group and then mark it. M1 section 3 and BR-1 say different things here. TO DO: decision by the team.
- CI does not run the browser tests or the check for full coverage of the grading rules. They are run by hand.

## 7. Contributions

See [the statement for M3](contributions/m3.md). Each member writes their own row. The confidential peer evaluation is handed in separately.
