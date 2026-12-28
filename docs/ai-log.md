# AI usage and verification log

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
