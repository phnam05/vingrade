# AI usage and verification log

What people decided and corrected is in the [decision log](decision-log.md).

Add one entry for each task done with an AI agent, on the same day. Record what really happened; mistakes you caught are useful evidence. No passwords or personal data.

Copy this for each entry:

```markdown
## <date>: <task>

| Field | Record |
|---|---|
| Person | |
| Agent and model | |
| What was specified | |
| What was generated | |
| How it was checked | |
| What was wrong | |
| How the instructions were refined | |
| Commit or pull request | |
```

## 2026-12-26 to 28: M1 requirements specification (version 1.0)

| Field | Record |
|---|---|
| Person | Nam |
| Agent and model | Claude Code, Claude Opus 5.6 |
| What was specified | Write M1 from the course guidelines, the pitch and the prototype's source code |
| What was generated | First draft of the specification |
| How it was checked | Nam first skimmed the draft, then had the agent ask 17 questions about facts, rules and scope, and answered them. The specification was also compared with written feedback from the client instructor |
| What was wrong | Some priorities did not match what Nam wanted, and presentation order was missing. The draft planned student sign-in, which Nam rejected because the app is only for instructors and graders. It did not cover forgotten passwords, how instructor accounts are created, or a grader who never submits |
| How the instructions were refined | Student accounts were removed and the gaps filled. Nam added the grader comparison and asked for only a subtle sign when graders disagree. Spreadsheet export became a Must; the caution sign and change-history page became Shoulds; presentation order was added to FR-5 |
| Commit or pull request | Before the repository existed |

## 2026-12-28: pitch update

| Field | Record |
|---|---|
| Person | Nam |
| Agent and model | Claude Code, Claude Opus 5.6 |
| What was specified | Compare the pitch with the professor's new instructions and add what was missing, on one page |
| What was generated | Revised pitch with the track, architecture, AI agent and team roles |
| How it was checked | Page count and a visual check of the exported PDF by the agent. Nam read the PDF and found it unclear about what the app does and hard to read, which led to the next pitch entry |
| What was wrong | The earlier pitch lacked four required items. The first three revisions ran onto a second page |
| How the instructions were refined | Wording was shortened until it fitted, without removing features |
| Commit or pull request | Before the repository existed |

## 2026-12-28: repository setup

| Field | Record |
|---|---|
| Person | Nam |
| Agent and model | Claude Code, Claude Opus 5.6 |
| What was specified | Create a shared repository that teammates and their agents can work from |
| What was generated | README, AGENTS.md, project guide, task files, and M1 converted from Word to Markdown |
| How it was checked | A script compared the Word text with the Markdown: all 47 scenarios were present, and only the student IDs, contribution table and AI note were left out on purpose. Nam chose a shared repository instead of sending files in the group chat. Nam did not record a separate check of the files |
| What was wrong | Nothing found yet |
| How the instructions were refined | Not needed yet |
| Commit or pull request | First commit |

## 2026-12-28 to 29: pitch redesign (version 3)

| Field | Record |
|---|---|
| Person | Nam |
| Agent and model | Claude Code, Claude Opus 5.6 |
| What was specified | Make the pitch easier to read, show the real problem behind the prototype, and explain how we work with AI agents, on one page |
| What was generated | A new layout with a comparison table, an architecture diagram and a team table, and a text file from which the PDF is built |
| How it was checked | Nam read each version, edited the text by hand several times, and accepted or rejected the agent's wording suggestions one by one. Nam approved the final PDF and submitted it |
| What was wrong | Nam found that version 2 undersold the problem, looked sloppy and said too little about agents. In version 3, a figure wasted space, unstable Wi-Fi was listed as if we would build it, quotation marks came back after Nam had asked for none, and the AI features looked like an afterthought |
| How the instructions were refined | The figure became a table, Gemini was added to the technology, the text was paraphrased without quotation marks, and the AI features got their own list. The no-quotation-marks rule was saved for later work |
| Commit or pull request | Kept outside this repository; submitted on Canvas |

## 2026-12-29: M1 version 1.1, matched to the final pitch

| Field | Record |
|---|---|
| Person | Nam |
| Agent and model | Claude Code, Claude Opus 5.6 |
| What was specified | Make M1 consistent with the final pitch and the team's plan, and list what changed |
| What was generated | Canvas file import and export, the timer and next group as a Must, presentation order, an optional AI comment draft (BR-12, FR-22, US-18), and corrected facts about the prototype. Tasks 01, 02 and 04 and AGENTS.md were updated to match |
| How it was checked | The agent compared the pitch and M1 with the prototype's source code, and checked by script that IDs are unique and each requirement links to an existing story. Nam decided that prototype code may be reused, received a list of every change, and approved it. Nam did not record a full read of the document, and no teammate reviewed it before merging |
| What was wrong | Version 1.0 said the prototype did not point out disagreement, but its code warns above 2 points. It also said the app would be rebuilt from scratch, but parts will be reused |
| How the instructions were refined | Claims about the prototype are now checked against its code |
| Commit or pull request | [Pull request 1](https://github.com/phnam05/vingrade/pull/1) |

## 2026-12-29: M1 version 1.2, AI features

| Field | Record |
|---|---|
| Person | Nam |
| Agent and model | Claude Code, Claude Opus 5.6 |
| What was specified | Make AI feedback a main feature, and add a class summary and rubric suggestions, in the pitch, M1 and the task files |
| What was generated | BR-12 rewritten; BR-13, BR-14, FR-23 to FR-25, NFR-12, US-19 and US-20 added; US-18 extended and raised to Must; time limits added to US-02. Tasks 01, 02 and 04 and AGENTS.md updated to match |
| How it was checked | The agent checked by script that IDs are unique and each requirement links to an existing story with the same priority. Nam approved the three features and their priorities before the change. Nam did not record a full read of the document, and no teammate reviewed it before merging. The 90% target in NFR-12 is the agent's proposal and still needs the team's agreement |
| What was wrong | The agent first suggested stronger offline grading as the main feature. Nam rejected it and chose turning graders' notes into full feedback. Version 1.1 had a timer, but no requirement let the instructor set the time limits. Its rule that marks are never sent to the LLM did not allow a class summary that uses marks |
| How the instructions were refined | BR-13 now lists exactly what each AI feature may send |
| Commit or pull request | [Pull request 2](https://github.com/phnam05/vingrade/pull/2) |

## 2026-12-29: instructions for teammates and their agents

| Field | Record |
|---|---|
| Person | Nam |
| Agent and model | Claude Code, Claude Opus 5.6 |
| What was specified | Compare our task files with the ones Nam used in another course project, and add what teammates need to work on their own |
| What was generated | A table of who does what and a starting prompt in the README, rules for agents that help a teammate, and a list of what counts as finished |
| How it was checked | The agent checked that every link in the README points to an existing file. Whether the instructions are clear will show when teammates use them |
| What was wrong | The task files did not say what to do when stuck or how to work without a coding agent, and nothing told agents to explain the work to a beginner |
| How the instructions were refined | These points were added to the README, `AGENTS.md` and `tasks/README.md` |
| Commit or pull request | Commit `f77b568` |

## 2026-12-29: first versions of tasks 02 to 05

| Field | Record |
|---|---|
| Person | Nam |
| Agent and model | Claude Code, Claude Opus 5.6 |
| What was specified | Make the first versions of tasks 02 to 05 now, so that the team does not wait, and let the teammates check them before merging |
| What was generated | One pull request for each task. Tasks 02 to 05 and the README now ask each teammate to check, correct and complete the first version |
| How it was checked | Nam approved the plan before the work started. The checks of each result are in the entries below |
| What was wrong | The task files told teammates to create work that would already exist |
| How the instructions were refined | Two parts of the test strategy were left empty on purpose, because an AI cannot do them: the risks Huy saw while grading, and results calculated by hand |
| Commit or pull request | [Pull request 3](https://github.com/phnam05/vingrade/pull/3) |

## 2026-12-29: project skeleton and CI (task 03)

| Field | Record |
|---|---|
| Person | Nam (first version), Kiên (check and corrections) |
| Agent and model | Claude Code, Claude Opus 5.6. Kiên's agent: TO DO (Kiên) |
| What was specified | Task 03 as written |
| What was generated | A small FastAPI app with a health check, one test, the CI workflow, and README commands |
| How it was checked | The agent ran the install, linting, formatting, type check, tests and the app on Windows; all passed. The test that CI can fail was left for Kiên. Nam's own check: TO DO (Nam). Teammate's check: TO DO (Kiên) |
| What was wrong | The first version used `httpx` for tests, which gave a warning that it is out of date with this version of FastAPI. Found by the teammate: TO DO (Kiên) |
| How the instructions were refined | `httpx` was replaced with `httpx2`, and the warning disappeared. |
| Commit or pull request | [Pull request 4](https://github.com/phnam05/vingrade/pull/4) |

## 2026-12-29: architecture and UML (task 02)

| Field | Record |
|---|---|
| Person | Nam (first version), Long (check and corrections) |
| Agent and model | Claude Code, Claude Opus 5.6. Long's agent: TO DO (Long) |
| What was specified | Task 02 as written |
| What was generated | `docs/design/architecture.md` with six diagrams, three patterns, design decisions and open questions |
| How it was checked | The agent drew all six diagrams with Mermaid and looked at each one, and checked by script that every requirement ID exists. Nam's own check: TO DO (Nam). Teammate's check: TO DO (Long) |
| What was wrong | Designing showed gaps in M1, such as an instructor who leaves the panel to see hidden marks. They are listed as open questions. Found by the teammate: TO DO (Long) |
| How the instructions were refined | Not needed yet. |
| Commit or pull request | [Pull request 5](https://github.com/phnam05/vingrade/pull/5) |

## 2026-12-29: test strategy (task 04)

| Field | Record |
|---|---|
| Person | Nam (first version), Huy (check and corrections) |
| Agent and model | Claude Code, Claude Opus 5.6. Huy's agent: TO DO (Huy) |
| What was specified | Task 04 as written, with expected values left blank |
| What was generated | `docs/design/test-strategy.md` |
| How it was checked | The agent checked by script that US-01 to US-20 and NFR-1 to NFR-12 all appear. Nam's own check: TO DO (Nam). Teammate's check: TO DO (Huy) |
| What was wrong | The permission table showed a case M1 does not cover: someone who joins the panel after a group is finalised. Found by the teammate: TO DO (Huy) |
| How the instructions were refined | Not needed yet. |
| Commit or pull request | [Pull request 6](https://github.com/phnam05/vingrade/pull/6) |

## 2026-12-29: milestone report (task 05)

| Field | Record |
|---|---|
| Person | Nam (first version), Duy Anh (check and corrections) |
| Agent and model | Claude Code, Claude Opus 5.6. Duy Anh's agent: TO DO (Duy Anh) |
| What was specified | Task 05 as written, using only facts from the repository |
| What was generated | `docs/report-m1-m2.md`, with "TO DO" where something has not happened yet |
| How it was checked | The agent checked the length and the links. Nam's own check: TO DO (Nam). Teammate's check: TO DO (Duy Anh) |
| What was wrong | Nothing found yet. Found by the teammate: TO DO (Duy Anh) |
| How the instructions were refined | Not needed yet. |
| Commit or pull request | [Pull request 7](https://github.com/phnam05/vingrade/pull/7) |

## 2026-12-29: M1 version 1.3 and the design questions

| Field | Record |
|---|---|
| Person | Nam |
| Agent and model | Claude Code, Claude Opus 5.6 |
| What was specified | Settle the open questions from tasks 02 and 04, and update M1, the architecture, the test strategy and the report to match |
| What was generated | BR-15 and four scenarios added; BR-1, BR-10, FR-3, NFR-12 and section 8 changed. The decision log was created from Nam's messages in the saved Claude Code conversations |
| How it was checked | Nam answered the questions and approved the changes before they were made. The agent checked by script that IDs are unique and counted the scenarios. No teammate has reviewed the changes yet |
| What was wrong | The agent had put the 90% target of NFR-12 into M1 without asking Nam clearly. It proposed blocking people from rejoining as graders, which Nam rejected. It presented the timer as an open question, although the prototype already answered it. M1 did not say that graders can be changed during a session |
| How the instructions were refined | "Panel" was replaced with plain words. Corrections and decisions by a person now go in the decision log (`AGENTS.md`, rule 10) |
| Commit or pull request | The commit that added this entry, and pull requests [5](https://github.com/phnam05/vingrade/pull/5), [6](https://github.com/phnam05/vingrade/pull/6) and [7](https://github.com/phnam05/vingrade/pull/7) |

## 2026-12-29: second check of the architecture, and proof that CI can fail

| Field | Record |
|---|---|
| Person | Nam |
| Agent and model | Claude Code, Claude Opus 5.6 |
| What was specified | Explain the architecture in simple words, and do as much of the remaining M2 work as possible |
| What was generated | Corrections to sections 3 and 5 of the architecture, two CI runs, and links to the first versions in the README |
| How it was checked | The agent compared the architecture with M1. For CI, it broke a test on purpose: the pipeline failed at that test, and passed after the mistake was undone. Nam and the teammates have not checked the corrections yet |
| What was wrong | The agent's first version let a removed grader who had already submitted see all marks, which contradicts BR-15. It also did not check that a group was still open when an AI draft was approved, so a finalised comment could change |
| How the instructions were refined | The diagram now refuses graders who are not assigned to the session, and approval checks that the group is not finalised |
| Commit or pull request | [Pull request 5](https://github.com/phnam05/vingrade/pull/5) and [pull request 8](https://github.com/phnam05/vingrade/pull/8) |

## 2026-12-29: sign-in and accounts (US-01)

| Field | Record |
|---|---|
| Person | Nam (first version), Kiên (check and corrections) |
| Agent and model | Claude Code, Claude Opus 5.6 |
| What was specified | US-01, FR-1, FR-2, FR-17, FR-18 and NFR-2 from M1, the layers and patterns in the architecture, and PostgreSQL from a Python package |
| What was generated | The rules, database tables and pages for accounts, two commands for the team, test setup with a real PostgreSQL, 48 tests, and a script that breaks a rule on purpose |
| How it was checked | The agent ran all checks; 48 tests passed. It then broke ten rules on purpose, and a test noticed each one. It also activated an account, entered a wrong password, signed in and signed out in a real browser. Nam's own check: TO DO (Nam). Teammate's check: TO DO (Kiên) |
| What was wrong | M1 lets an instructor make a reset link for a grader, without a limit. With that, an instructor could add someone else's grader to their own course, reset the password and get into the other course. Found by the agent while writing the rule. The permission reviewer (next entry) then found that two requests at the same moment could leave two working links, or keep a sign-in with the old password after a reset; that nothing recorded who made a link; and that link secrets were written to the server's log. Found by the teammate: TO DO (Kiên) |
| How the instructions were refined | The app refuses such a link when the person is an instructor or also works in a course of another instructor. The team can still make one with a command. Requests about one account now wait for each other, with a test for each case, and the maker and time of a link are kept |
| Commit or pull request | [Pull request 9](https://github.com/phnam05/vingrade/pull/9) |

## 2026-12-29: a subagent and a skill for checking

| Field | Record |
|---|---|
| Person | Nam |
| Agent and model | Claude Code, Claude Opus 5.6 |
| What was specified | M3 asks for a scoped subagent and a custom skill. Both should do a job the project needs: finding hidden marks that leak, and checking a story in the same way every time |
| What was generated | `permission-reviewer`, a subagent with only the tools for reading and searching, and `verify-story`, a skill with six steps and a script that breaks a rule on purpose |
| How it was checked | The script was used on sign-in: it noticed all eight deliberate mistakes. The subagent's first review is recorded below. Nam's own check: TO DO (Nam). |
| What was wrong | In its first review, of sign-in, the subagent reported five problems. The agent followed each one in the code and all five were real, although every test had passed. Four were corrected on the sign-in branch. The fifth, a link that stays valid after the grader joins another instructor's course, is corrected with US-02, which adds the code for joining. The subagent also pointed out a risk that comes from FR-17 itself: an instructor who makes a reset link for a grader could use it to sign in as that grader. For this first review, the new subagent was not loaded yet, so a general agent was told to follow its file |
| How the instructions were refined | The app now records who made each link and when. Whether that is enough is a question for Nam and Kiên |
| Commit or pull request | [Pull request 10](https://github.com/phnam05/vingrade/pull/10) |

## 2026-12-29: courses, graders and time limits (US-02)

| Field | Record |
|---|---|
| Person | Nam (first version), Long (check and corrections) |
| Agent and model | Claude Code, Claude Opus 5.6 |
| What was specified | US-02, FR-2, FR-3, FR-23 and BR-15 from M1, and one place for permission checks as in the architecture |
| What was generated | Course and session pages, adding and removing graders, time limits, a database step and 38 tests, including a table of who may do what |
| How it was checked | The agent ran all checks. It broke six rules on purpose, and a test noticed each one. It created a course, a session and three graders in a real browser. Nam's own check: TO DO (Nam). Teammate's check: TO DO (Long) |
| What was wrong | The first tests did not try a grader of the course who is not assigned to this session. The coverage report showed that this refusal was never tested. Found by the teammate: TO DO (Long) |
| How the instructions were refined | A test for this case was added. An old password link now stops working when a grader joins another course, as the permission reviewer had pointed out. Three scenarios need marks or groups, so they are tested in later pull requests |
| Commit or pull request | [Pull request 11](https://github.com/phnam05/vingrade/pull/11) |

## 2026-12-29: rubric and its lock (US-03)

| Field | Record |
|---|---|
| Person | Nam (first version), Long (check and corrections) |
| Agent and model | Claude Code, Claude Opus 5.6 |
| What was specified | US-03, FR-4 and BR-7 from M1 |
| What was generated | A rubric page with an editor, checks that list every mistake at once, the lock, the tables for groups and marks that the lock needs, and 33 tests |
| How it was checked | The agent ran all checks and built a rubric with four criteria in a real browser. It broke four rules on purpose. Nam's own check: TO DO (Nam). Teammate's check: TO DO (Long) |
| What was wrong | One of the four deliberate mistakes was not noticed: no test covered levels sent in a different order. Later, the app failed in the browser. The agent blamed the automatic reload of the development server and changed the start command, but the error came back. The real cause was a leftover process from its own earlier test. Found by the teammate: TO DO (Long) |
| How the instructions were refined | The missing test was added. The agent tested its claim about the reload, found it wrong, and undid the change. Lesson: read the error and test an explanation before writing it into the code |
| Commit or pull request | [Pull request 12](https://github.com/phnam05/vingrade/pull/12) |

## 2026-12-29: importing and correcting groups (US-04, US-05)

| Field | Record |
|---|---|
| Person | Nam (first version), Long (check and corrections) |
| Agent and model | Claude Code, Claude Opus 5.6 |
| What was specified | US-04, US-05 and the scenario about one group's time limit from US-02, with files from Canvas, Excel and other programs |
| What was generated | A file reader, a preview before saving, pages for moving, merging, adding and removing, and 56 tests, including one with 97 students in 32 groups |
| How it was checked | The agent ran all checks and imported an invented Canvas file with 98 rows in a real browser. It broke six rules on purpose, and a test noticed each one. The coverage report showed one case that was not tested, two people changing the same group at once, and a test was added. Nam's own check: TO DO (Nam). Teammate's check: TO DO (Long) |
| What was wrong | M1 does not say what happens to students whom Canvas lists without a group. As an error, they would stop the import of an unchanged Canvas file. The column names of the Canvas export come from the agent's knowledge and have not been compared with a real file. Found by the teammate: TO DO (Long) |
| How the instructions were refined | Students without a group are now shown in the preview and not imported. Comparing with a real export is a step in task 14 |
| Commit or pull request | [Pull request 13](https://github.com/phnam05/vingrade/pull/13) |

## 2026-12-29: marking, independent grading, history and timer (US-06, 07, 08, 11, 17)

| Field | Record |
|---|---|
| Person | Nam (first version), Huy (check and corrections) |
| Agent and model | Claude Code, Claude Opus 5.6 |
| What was specified | US-06 to US-08, US-11, US-17, BR-1 to BR-4, NFR-4 and NFR-5, and the marking page of the prototype as an example |
| What was generated | The marking page with autosave and timer, one function that decides who sees marks, exact averages, a history that the database protects, and 47 tests, of which 7 run in a real browser |
| How it was checked | The agent ran all checks. A browser test stayed without a connection for 60 seconds while typing, and nothing was lost. The agent broke ten rules on purpose, and a test noticed each one. The permission reviewer read all features up to here. The agent also marked a group as two graders in a real browser. Nam's own check: TO DO (Nam). Teammate's check: TO DO (Huy) |
| What was wrong | A test showed that saving without a change added a false history entry, because 1 and 1.00 were compared as text. The permission reviewer found three problems that all tests had missed: on a shared computer, an open page of one grader could be saved under the name of the next one; two removals at the same moment could leave a grader in the course; and an error message named a grader who only had a private draft. One of the deliberate mistakes changed only a comment in the code, so the agent repeated it properly. Found by the teammate: TO DO (Huy) |
| How the instructions were refined | Points are now written in one way in the history. Each page says whose mark it is, and the server refuses it for anyone else. All problems have a test |
| Commit or pull request | [Pull request 14](https://github.com/phnam05/vingrade/pull/14) |

## 2026-12-29: finalising and reopening (US-09)

| Field | Record |
|---|---|
| Person | Nam (first version), Duy Anh (check and corrections) |
| Agent and model | Claude Code, Claude Opus 5.6 |
| What was specified | US-09, BR-6, BR-9 and the finalising part of BR-15 |
| What was generated | The final mark section on the group page, reopening, history entries for both, and 25 tests |
| How it was checked | The agent ran all checks and finalised a group in a real browser. It broke five rules on purpose; four were noticed at once. Nam's own check: TO DO (Nam). Teammate's check: TO DO (Duy Anh) |
| What was wrong | A test showed that finalising a second time with other scores crashed, because the new scores were saved before the old ones were removed. No test noticed when the lock on a group was removed, and the first two attempts at a test were too weak, because the database also waits for another reason. A screenshot showed that a finalised group still said that marks can be changed. Found by the teammate: TO DO (Duy Anh) |
| How the instructions were refined | The scores of an earlier time are now reused. The lock is tested on a reopened group, and the test was seen to fail without the lock |
| Commit or pull request | [Pull request 15](https://github.com/phnam05/vingrade/pull/15) |

## 2026-12-29: feedback sheets and exports (US-10, US-12)

| Field | Record |
|---|---|
| Person | Nam (first version), Duy Anh (check and corrections) |
| Agent and model | Claude Code, Claude Opus 5.6 |
| What was specified | US-10, US-12, BR-8, BR-10, and the Canvas rules that the prototype already used |
| What was generated | Feedback sheets as web pages in one file, a list of marks, a file for Canvas with a check before the download, and 30 tests |
| How it was checked | The agent ran all checks and downloaded every kind of file in a real browser, with an invented gradebook. It broke six rules on purpose. A test noticed five; the sixth was harmless, because the same permission check runs a second time. Nam's own check: TO DO (Nam). Teammate's check: TO DO (Duy Anh) |
| What was wrong | The agent had hidden the final mark from instructors who also mark, although M1 (section 3) lets every instructor see and export final marks. Its own test had confirmed the mistake. The columns of the Canvas gradebook come from the prototype and have not been compared with a real export. Found by the teammate: TO DO (Duy Anh) |
| How the instructions were refined | The page and the test now follow M1. Comparing with a real export is a step in task 17 |
| Commit or pull request | [Pull request 16](https://github.com/phnam05/vingrade/pull/16) |

## 2026-12-29: AI feedback drafts (US-18)

| Field | Record |
|---|---|
| Person | Nam |
| Agent and model | Claude Code, Claude Opus 5.6 |
| What was specified | US-18, BR-12 to BR-14, and Google's current documentation |
| What was generated | A Gemini adapter, drafts with sources, approval by the instructor, a practice mode without AI, and 33 tests with a pretend service |
| How it was checked | The agent ran all checks and tried the page in a real browser with the practice mode. It broke seven rules on purpose. **Gemini itself was never called, because there is no key yet**, so the request format comes from the documentation only. NFR-12 (90% supported sentences) is not measured. Nam's own check: TO DO (Nam). |
| What was wrong | Google recommends a newer interface than the one the agent knew. By default it stores every request at Google. Two of the deliberate mistakes were not noticed: one was harmless, because the page hides the draft as well; the other showed that no test checked whether a database connection stays busy while the AI is writing |
| How the instructions were refined | The agent read the documentation before writing the adapter and switched the storing off, with a test for it. The missing test was added |
| Commit or pull request | [Pull request 17](https://github.com/phnam05/vingrade/pull/17) |

## 2026-12-29: caution signs, history, progress and grader comparison (US-13 to US-16)

| Field | Record |
|---|---|
| Person | Nam (first version), Huy (check and corrections) |
| Agent and model | Claude Code, Claude Opus 5.6 |
| What was specified | US-13 to US-16, BR-1, BR-5 and BR-11 |
| What was generated | Four pages and signs that only read data, and 22 tests. Also corrections to finalising, exports and AI drafts after a permission review |
| How it was checked | The agent ran all checks and looked at the pages in a real browser. It broke seven rules on purpose; six were noticed at once. The permission reviewer then read everything since marking and reported seven findings. Nam's own check: TO DO (Nam). Teammate's check: TO DO (Huy) |
| What was wrong | A test showed that the history was seven hours wrong: the database gives times in the time zone of its computer, but the page called them UTC. A server in UTC would have hidden this. The reviewer found that all tests had missed these: the file for Canvas could give a mark to the wrong student when names are almost the same or one student fits two rows; a download during finalising could contain an old mark; a confirmation to finalise also covered graders added later; a broken connection to the AI service gave an error page; and a name with a semicolon could become a formula. Found by the teammate: TO DO (Huy) |
| How the instructions were refined | Times are converted before they are shown. All five problems are corrected, each with a test that was seen to fail without the correction. One finding needs a decision by the team: an instructor who also marks can see a final mark, reopen the group and then mark it, because M1 section 3 and BR-1 say different things |
| Commit or pull request | [Pull request 18](https://github.com/phnam05/vingrade/pull/18) |

## 2026-12-29: class summary and rubric suggestion (US-19, US-20)

| Field | Record |
|---|---|
| Person | Nam |
| Agent and model | Claude Code, Claude Opus 5.6 |
| What was specified | US-19, US-20, BR-12 and BR-13 |
| What was generated | Two features that use the same AI adapter, and 22 tests with a pretend service |
| How it was checked | The agent ran all checks, tried the rubric suggestion in a real browser with the practice mode, and broke six rules on purpose. A test noticed each one. **Gemini itself was never called.** Nam's own check: TO DO (Nam). |
| What was wrong | The type checker found that the agent's change had left out the step that turns Gemini's answer into our own objects. The rubric form would have asked for another suggestion instead of saving, because it had no address of its own; the agent saw this while planning the page, and there is now a test for it |
| How the instructions were refined | All three AI features now share one function for the request and its errors, so a new one cannot forget the time limit or the handling of a strange answer |
| Commit or pull request | [Pull request 19](https://github.com/phnam05/vingrade/pull/19) |

## 2026-12-29: security scans, threat model, Docker files, demo data and speed (M4 and M5 preparation)

| Field | Record |
|---|---|
| Person | Nam (first version), Kiên (check and corrections) |
| Agent and model | Claude Code, Claude Opus 5.6 |
| What was specified | The M4 and M5 items of the course instructions, NFR-6, NFR-8, NFR-11 |
| What was generated | Results of five scans, a threat model, drafts for the audit and the technical debt, a command for demo data, a speed test, an accessibility scan of 19 pages, a Dockerfile and a compose file |
| How it was checked | The agent ran the scans, the speed test and the browser tests. It made a colour too light on purpose to see the accessibility scan fail. **The Docker files were never run**, because the computer has no Docker. Nam's own check: TO DO (Nam). Teammate's check: TO DO (Kiên) |
| What was wrong | The scanners found nothing serious, although the reviews of the last days had found real problems. The first speed test showed that the list of groups was slow (95% within 547 ms), because the caution signs loaded all marks for every grader. Found by the teammate: TO DO (Kiên) |
| How the instructions were refined | The signs in the list are now only for instructors, as US-13 says. All requests: 95% within 211 ms instead of 439 ms on the same computer |
| Commit or pull request | [Pull request 20](https://github.com/phnam05/vingrade/pull/20) |

## 2026-12-29: drafts of the M3 and M4 reports

| Field | Record |
|---|---|
| Person | Nam (first version). Everyone fills in their own parts |
| Agent and model | Claude Code, Claude Opus 5.6 |
| What was specified | The M3 and M4 items of the course instructions, at most three pages each, with facts from the repository only |
| What was generated | `docs/report-m3.md`, `docs/report-m4.md` and two empty contribution statements |
| How it was checked | The agent added up the numbers from the entries above and tried all open pull requests together on a local copy: no conflicts. Nam's own check: TO DO (Nam). |
| What was wrong | The agent first counted seven threats to the app in the threat model; there are eight. It also wrote that `main` cannot be protected because the repository is private. A check on GitHub showed that it is public |
| How the instructions were refined | Not needed yet. |
| Commit or pull request | [Pull request 21](https://github.com/phnam05/vingrade/pull/21) |
