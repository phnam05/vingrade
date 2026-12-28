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

## 2026-12-28: M1 requirements specification

| Field | Record |
|---|---|
| Person | Nam |
| Agent and model | Claude Code. Model: to be filled in by Nam |
| What was specified | Write M1 from the course guidelines, the pitch and the prototype's source code |
| What was generated | First draft of the specification |
| How it was checked | Nam reviewed it, and it was compared with written feedback from the client instructor |
| What was wrong | Some priorities did not match what the team wanted, and presentation order was missing |
| How the instructions were refined | Spreadsheet export became a Must; the caution sign and change-history page became Shoulds; presentation order was added to FR-5 |
| Commit or pull request | Before the repository existed |

## 2026-12-28: pitch update

| Field | Record |
|---|---|
| Person | Nam |
| Agent and model | Claude Code, Claude Opus 5.6 |
| What was specified | Compare the pitch with the professor's new instructions and add what was missing, on one page |
| What was generated | Revised pitch with the track, architecture, AI agent and team roles |
| How it was checked | Page count and a visual check of the exported PDF by the agent. Nam's own check: to be filled in |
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
| How it was checked | A script compared the Word text with the Markdown: all 47 scenarios were present, and only the student IDs, contribution table and AI note were left out on purpose. Nam's own check: to be filled in |
| What was wrong | Nothing found yet |
| How the instructions were refined | Not needed yet |
| Commit or pull request | First commit |

## 2026-12-29: M1 version 1.1, matched to the final pitch

| Field | Record |
|---|---|
| Person | Nam |
| Agent and model | Claude Code, Claude Opus 5.6 |
| What was specified | Make M1 consistent with the final pitch and the team's plan, and list what changed |
| What was generated | Canvas file import and export, the timer and next group as a Must, presentation order, an optional AI comment draft (BR-12, FR-22, US-18), and corrected facts about the prototype. Tasks 01, 02 and 04 and AGENTS.md were updated to match |
| How it was checked | The agent compared the pitch and M1 with the prototype's source code, and checked by script that IDs are unique and each requirement links to an existing story. Nam's own check: to be filled in |
| What was wrong | Version 1.0 said the prototype did not point out disagreement, but its code warns above 2 points. It also said the app would be rebuilt from scratch, but parts will be reused |
| How the instructions were refined | Claims about the prototype are now checked against its code |
| Commit or pull request | Branch `docs/m1-match-pitch` |

## 2026-12-29: M1 version 1.2, AI features

| Field | Record |
|---|---|
| Person | Nam |
| Agent and model | Claude Code, Claude Opus 5.6 |
| What was specified | Make AI feedback a main feature, and add a class summary and rubric suggestions, in the pitch, M1 and the task files |
| What was generated | BR-12 rewritten; BR-13, BR-14, FR-23 to FR-25, NFR-12, US-19 and US-20 added; US-18 extended and raised to Must; time limits added to US-02. Tasks 01, 02 and 04 and AGENTS.md updated to match |
| How it was checked | The agent checked by script that IDs are unique and each requirement links to an existing story with the same priority. Nam's own check: to be filled in |
| What was wrong | Version 1.1 had a timer, but no requirement let the instructor set the time limits. Its rule that marks are never sent to the LLM did not allow a class summary that uses marks |
| How the instructions were refined | BR-13 now lists exactly what each AI feature may send |
| Commit or pull request | Branch `docs/m1-ai-features` |
