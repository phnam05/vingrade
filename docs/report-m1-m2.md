# Milestone report: M1 and M2

COMP5320 Advanced Software Engineering, Track A · 30 December 2026, made by Nam with Claude Code

## 1. The system

VinGrade is a web app for courses where several graders mark the same student presentation. Graders mark independently, and the instructor gives each group one final mark with feedback. An AI service helps with the writing, but never gives marks.

The requirements come from a prototype used in two live grading sessions, with 32 groups, 97 students and three graders per group. Independent grading worked. But groups and the rubric were written into the code, feedback sheets needed a script, and changed marks left no record ([requirements, section 1](requirements/requirements.md)).

## 2. What M1 delivered

Everything is in [the requirements specification](requirements/requirements.md), version 1.4.

| Required item | What we have | Where |
|---|---|---|
| Personas | Two: an instructor and a grader | Section 2 |
| Functional requirements | 25, each with a priority and a story, plus 15 rules | Sections 3 and 4 |
| Non-functional requirements | 12, each with a way to check it | Section 5 |
| User stories | 20 prioritised stories with 78 Gherkin scenarios | Section 6 |
| Definition of Done | Nine conditions | Section 7 |

The central rule is BR-1: a grader cannot see other marks for a group before submitting their own. It also applies to an instructor who is grading.

**Team review (task 01):** each teammate has a part of M1 to review. No review has been recorded in the repository as of 30 December.

## 3. What M2 delivered

| Required item | What we have | Where |
|---|---|---|
| Architecture and UML | Component, class, sequence and state diagrams for one application with three layers | [Architecture](design/architecture.md) |
| Justified patterns | Policy, repository with a unit of work, and adapter, each compared with a simpler option | [Architecture, section 7](design/architecture.md#7-design-patterns) |
| Test strategy | Four levels of testing, permission tests for every role, and rules for tests written by AI | [Test strategy](design/test-strategy.md) |
| CI pipeline | Linting, formatting, type checking and tests with at least 80% coverage, on every pull request | [Workflow](../.github/workflows/ci.yml) |

The code in this milestone is a skeleton: the app starts and answers a health check. First versions of the features are in open pull requests that build on it ([9](https://github.com/phnam05/vingrade/pull/9) to [20](https://github.com/phnam05/vingrade/pull/20)). They belong to M3 and later, and no teammate has reviewed them yet.

**CI proof:** [first run on GitHub](https://github.com/phnam05/vingrade/actions/runs/52387002791). In [pull request 8](https://github.com/phnam05/vingrade/pull/8), a test was broken on purpose and [the pipeline failed](https://github.com/phnam05/vingrade/actions/runs/52452052088). The mistake was undone and [it passed again](https://github.com/phnam05/vingrade/actions/runs/52452157841). Nam's agent ran this.

**Design in one example.** Checks for hidden marks are in the `grading` layer. If a grader has not submitted, the other marks are not even loaded from the database, so they cannot reach the browser by accident.

## 4. How we checked AI output

We used Claude Code for the specification and the first versions of the M2 work. [The AI log](ai-log.md) records each task: what was asked, what was made, how it was checked and what was wrong. [The decision log](decision-log.md) shows what people decided, corrected and rejected. Examples:

| What was wrong | How we noticed | What we changed |
|---|---|---|
| The first specification planned student sign-in | Nam answered the agent's questions about scope and rejected it | Student accounts were removed |
| Version 1.0 said the prototype did not point out disagreement between graders | Comparing it with the prototype's code | The text was corrected, and claims are now checked against the code |
| Version 1.1 had a timer, but nobody could set its time limits | Found while preparing version 1.2 | FR-23 and scenarios were added |
| The project skeleton used an outdated test library | A warning when the tests ran | The library was replaced |

**M2 checks by teammates:** none recorded as of 30 December. The mistakes above were found by Nam or by the agent.

## 5. Known gaps

- M1 versions 1.1 to 1.4 reached `main` without a teammate's review, and none has been recorded since.
- Pull requests 4 to 7 (all of M2 and this report) were merged on 30 December with Nam's approval, but without a teammate's review.
- Some early text changes went straight to `main`, without a pull request.
- The Canvas file formats have not been checked against real exports.
- The 90% target for AI feedback (NFR-12) was proposed by the AI agent. Nam accepted it on 29 December, with 5 test groups. The other members have not confirmed it yet.
- Nam decided the questions that came up during design ([architecture, section 9](design/architecture.md#9-questions-that-came-up-while-designing)). Long, who leads architecture, has not confirmed them yet.
- The worked examples in [the test strategy, section 5](design/test-strategy.md#5-worked-examples) were calculated by the AI agent. They match the scoring code, but the same agent wrote both, so a person still has to calculate them by hand.

## 6. What comes next

M3 is due on January 11: features built with agents, a subagent, a custom skill and evidence of checking. Building the first versions already tested the design: every feature fitted into the three layers. The next step is for each teammate to check the features they own ([tasks 11 to 20](https://github.com/phnam05/vingrade/blob/release/m4-m5-prep/tasks/README.md)).

## 7. Contributions

See the statements for [M1](contributions/m1.md) and [M2](contributions/m2.md). They show what was recorded as of 30 December.
