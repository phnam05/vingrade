# Project guide

Facts come from the professor's *COMP5320 Agentic Team Project Instructions, Fall 2026*. We are on **Track A**, so ignore everything about Track B.

## Deadlines

All at 23:59. The project is worth 40% of the course.

| Milestone | Due | Weight | Contents |
|---|---|---|---|
| Pitch | Tue Dec 29 | none | One page |
| M1 Specification | Mon Jan 4 | 7% | Personas, requirements, user stories with acceptance criteria, Definition of Done |
| M2 Design and infrastructure | Mon Jan 4 | 7% | Architecture and UML with justified patterns, test strategy, working CI (linting, type checking, tests) |
| M3 Agentic delivery | Mon Jan 11 | 10% | AGENTS.md, a subagent, a custom skill, features with verification evidence, peer evaluation |
| M4 Security | Fri Jan 15 | 7% | Security scan, human review of AI code, threat model of our AI workflow, fixes |
| M5 Demo | Mon Jan 18 | 9% with the submission | 15 minutes plus 5 of questions. Unexcused absence scores zero for the demo |
| M5 Final submission | Wed Jan 20 | | Deployed release, technical-debt assessment, licence, privacy and responsible-AI audit, 10 to 15 page report, peer evaluation |

- Each milestone also needs a tagged release (`m1` to `m5`), a report of up to 3 pages (M1 to M4) and a contribution statement.
- Late work loses 20% at 1 day and 40% at 2 days. From 3 days it is not graded.
- Marking: completeness 40%, quality and correctness 30%, verification evidence 20%, engineering practice 10%.

## Roles

A lead makes sure the area gets done. Everyone writes and reviews code.

| Member | Leads |
|---|---|
| Nam | Product and AI agents; hands out tasks |
| Long | Architecture and backend |
| Kiên | Security and deployment |
| Huy | Testing and quality |
| Duy Anh | Documentation and AI log |

## Rules from the instructions

- Follow Specify, Generate, Verify, Refine for every task.
- Small commits, merged through pull requests that another member has really reviewed.
- Record every AI use in [ai-log.md](ai-log.md).
- Every member must be able to explain any part of the code. Marks can be adjusted individually.
- Invented or anonymised data only.
- Cite every library, dataset and source, and respect licences.

## Plan to Jan 4

| When | Work | Who |
|---|---|---|
| By Dec 31 | Review M1 (task 01) | All |
| By Jan 2 | Architecture and UML (task 02) | Long |
| By Jan 2 | Project skeleton and CI (task 03) | Kiên |
| By Jan 2 | Test strategy (task 04) | Huy |
| Jan 2 to 3 | Sign-in, the first small feature | Nam, Long |
| By Jan 3 | Milestone report (task 05) | Duy Anh |
| Jan 4 | Everyone checks, then tag and submit | Nam |
