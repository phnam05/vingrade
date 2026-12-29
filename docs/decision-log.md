# Decision log

Who decided what, and where a person corrected the AI agent. [The AI log](ai-log.md) records each task; this file records the human side of it.

Rows up to 29 December were summarised by Claude Code from Nam's messages in the saved conversations. They cover decisions and corrections about the project, not every message. Add new rows at the bottom, on the same day. No personal data.

**Type:** *Correction* = a person found something wrong. *Rejected* = a person turned a proposal down. *Decision* = a person chose the direction. *Accepted* = a person agreed to the agent's proposal.

| Date | Person | Type | What Claude Code did or proposed | What the person said or decided | Result |
|---|---|---|---|---|---|
| Dec 26 | Nam | Decision | | Build the project from Nam's own grading prototype, which had been used in two real sessions | Became VinGrade |
| Dec 26 | Nam | Correction | Wrote survey questions for the client instructor | The questions were odd and did not ask about the experience of using the app | Nam wrote and sent a different set |
| Dec 26 | Nam | Rejected | Planned student sign-in | The app is for instructors and graders only | Student accounts removed from M1 |
| Dec 26 | Nam | Decision | Asked how to show disagreement between graders | Only a subtle caution sign | BR-5 |
| Dec 26 | Nam | Decision | | Compare how strictly graders mark | FR-19, US-16 |
| Dec 27 | Nam | Correction | Listed spreadsheet export as a Should | Export is a main feature; the caution sign and change-history page are Shoulds | Priorities changed in the pitch and M1 |
| Dec 28 | Nam | Decision | Planned the team's tasks | Every task for a teammate must have context, instructions and a way to check the result | `tasks/TEMPLATE.md` |
| Dec 28 | Nam | Decision | Prepared files to send to teammates | Use one shared GitHub repository instead of the group chat | This repository |
| Dec 28 | Nam | Correction | Pitch version 2 | Looked sloppy, undersold the real problem and said too little about agents | Pitch version 3 |
| Dec 28 | Nam | Accepted | Proposed Canvas files as a main feature, and an optional AI feedback draft | Agreed to both | Pitch version 3 |
| Dec 29 | Nam | Correction | First layout of pitch version 3 | The figure wasted space, Gemini was missing from the technology, unstable Wi-Fi was listed as something we would build, and the team section looked unprofessional | Figure replaced by a table; text and layout corrected |
| Dec 29 | Nam | Decision | Said the app would be rebuilt from scratch | Reuse and improve parts of the prototype | M1 version 1.1 |
| Dec 29 | Nam | Rejected | Proposed other ways to make the project more ambitious, such as stronger offline grading | Turning graders' notes into full feedback with an LLM should be the main feature | US-18 became a Must |
| Dec 29 | Nam | Decision | | Include the class summary and rubric suggestion; the LLM never gives marks | US-19, US-20, BR-12 |
| Dec 29 | Nam | Decision | Asked for a teammate's review before merging M1 version 1.1 | Merge without it | Listed as a known gap in the milestone report |
| Dec 29 | Nam | Decision | Used pull requests for text changes too | Nam's text changes go straight to `main`; code goes through pull requests | Listed as a known gap, because the course asks for no direct pushes |
| Dec 29 | Nam | Decision | Planned to wait for teammates to do tasks 02 to 05 | Make first versions now and let teammates check them | Pull requests 3 to 7 |
| Dec 29 | Nam | Correction | Put a 90% quality target in M1 (NFR-12) | Asked what it was and when it had been agreed. It had not been clearly agreed | Explained, then accepted by Nam with 5 test groups instead of 10 |
| Dec 29 | Nam | Rejected | Proposed that people who had seen marks could not be added as graders again | Blocking graders makes no sense; marks are visible only to people inside the course | No blocking; noted in M1 section 8 |
| Dec 29 | Nam | Correction | Asked whether one timer per browser was enough | It is only a small timer on the grading screen, as in the prototype | Kept as in the prototype |
| Dec 29 | Nam | Correction | Left it unclear what happens when graders change during a session | Changing people and groups must be flexible | BR-15 and two scenarios |
| Dec 29 | Nam | Accepted | Proposed SQLAlchemy, Alembic and Jinja2; a rounding note; keeping an AI draft with a warning when notes change; a printable feedback page before PDF | Agreed to all | M1 version 1.3 and the architecture |
| Dec 29 | Nam | Decision | | Keep a record of what people decided and corrected | This file |
| Dec 29 | Nam | Decision | Suggested waiting for teammates until Jan 2 before finishing their parts | Do as much as possible now, so that the project is done early and teammates mainly review | Pull requests 5, 7 and 8; plan for the later milestones still to be agreed |
| Dec 29 | Nam | Accepted | Proposed that an instructor can add or remove a single student, with removing refused once the group has marks | Agreed | M1 version 1.4 (US-05) |
| Dec 29 | Nam | Accepted | Proposed PostgreSQL from the Python package `pixeltable-pgserver` for development and tests, instead of installing PostgreSQL or Docker | Agreed | Same setup for everyone and for CI |
| Dec 29 | Nam | Accepted | Proposed leaving pull request 4 open and building each feature on top of the one before | Agreed | Teammates can still review before anything is merged |
| Dec 29 | Nam | Accepted | Proposed who checks and owns which features: Kiên sign-in and permissions; Long course, rubric and groups; Huy marking, averages and timer; Duy Anh finalising, feedback sheets and export; Nam AI features | Agreed as a proposal. The teammates can change it | Named in each feature's task file |
| Dec 29 | Nam | Accepted | Presented a plan of 12 pull requests for the whole app | Approved the plan | One pull request for each feature |
| Dec 30 | Nam | Decision | Left Huy's risks and the hand calculations empty, because a person should do them | Fill them in now, together with the gaps in the report, so that M1 and M2 are ready to submit | Test strategy and report completed, and marked as not yet checked by a teammate |
| Dec 30 | Nam | Decision | Presented the M1 and M2 documents for review, with no teammate's review recorded | Approved them; merge pull requests 4 to 7 and create the tags | `m1` and `m2` released; listed as a known gap in the report |
| Dec 30 | Nam | Decision | Prepared M1 and M2 for submission with no contribution recorded for three members | There is still time, so every member reviews their part first | Reviews by comment until Jan 2; README and tasks 01 to 05 updated |
