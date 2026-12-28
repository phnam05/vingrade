# Task 02: architecture and UML design

| For | Deadline | Reviewer | Milestone |
|---|---|---|---|
| Long | Sat Jan 2, 23:59 | Nam | M2 |

## 1. Goal

Create `docs/design/architecture.md`: how the app is structured, with UML diagrams and reasons for the design patterns. M2 is marked on this, and we build the code from it.

## 2. Context files

| File | What to read | Why |
|---|---|---|
| `AGENTS.md` | Decided technology | The layers are already chosen |
| `docs/requirements/requirements.md` | Section 3, US-01, US-02, US-04 to US-12, US-17 to US-20, NFR-1 to NFR-5 | The hardest rules to design for |

## 3. Instructions

1. Draw the main objects on paper first: course, session, rubric, criterion, level, group, student, user, role, mark, result, history entry, time limit, AI draft. How do they connect?
2. Paste the prompt into your agent and compare its answer with your drawing.
3. Ask it about every part you don't understand, then simplify.

The document needs:
- a component diagram with the three layers, the database, and the Gemini Flash API
- a class diagram of the main objects
- a sequence diagram of a grader opening a group before and after submitting (US-07)
- a sequence diagram of a feedback draft, from request to approval (US-18)
- a state diagram of a group's result (BR-6)
- two or three design patterns, each with the problem it solves here, why it fits, and a simpler option we rejected
- a short list of design decisions

```text
Read AGENTS.md, tasks/02-architecture.md and docs/requirements/requirements.md.
Show me an outline and your proposed main objects first, and wait for my approval.
Then write docs/design/architecture.md with the content listed in section 3 of the task, using Mermaid
diagrams. Next to each design choice, name the requirement IDs it serves. Use only patterns that solve a
real problem in this app. Keep it small enough for five students to build by January 10. Write no code.
```

## 4. Limits

- Change only `docs/design/architecture.md` and the AI log.
- Keep the technology and layers from `AGENTS.md`.
- No extra services such as queues, caches or microservices. The Gemini Flash API is the only outside service, and grading must work without it.
- Canvas is used only through uploaded and downloaded files. There is no direct connection.

## 5. Check the result

| Check | How | Expected result |
|---|---|---|
| Diagrams display | Open the file on GitHub on your branch | Every diagram is drawn, with no error box |
| Hidden marks | Follow the sequence diagram | The `grading` layer decides, and no hidden mark reaches the browser |
| Instructor who also grades | Follow the same path for an instructor | They are also blocked until they submit (BR-1) |
| Change history | Find how a mark change is saved | The mark and its history entry are saved together (NFR-4) |
| Roles | Look at user, role and course in the class diagram | A role belongs to a user *in a course*, not to the user |
| Must stories | Go through US-01 to US-12, US-17 and US-18 | Each one can be built with these objects |
| AI feedback draft | Follow it from request to approval (BR-12 to BR-14, US-18) | `grading` checks permission first, only the criteria and submitted comments are sent, each sentence keeps its sources, and the app still works if Gemini is down |
| Other AI features | Do the same for US-19 and US-20 | They use the same Gemini component, send only what BR-13 allows, and cannot change a mark |

Mistakes the agent is likely to make:
- One role for each user everywhere (breaks FR-2).
- Checking permissions only in the page or route.
- Letting the Gemini component save a mark, final comment or rubric directly, without the instructor's approval.
- Fashionable patterns with no real reason.

## 6. Make sure you understand it

1. Why is the hidden-marks rule in the `grading` layer?
2. What would go wrong without your first design pattern?
3. What happens, step by step, when a grader changes a submitted mark?

## 7. Hand back

- [ ] Work is on branch `design/architecture`, in small commits
- [ ] You ran every check in section 5 yourself
- [ ] You added an entry to `docs/ai-log.md`, including what the agent got wrong
- [ ] You opened a pull request, pasted in your check results, and asked Nam to review
- [ ] You told Nam it is ready, and what is unfinished or uncertain
