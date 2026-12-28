# Task 04: test strategy

| For | Deadline | Reviewer | Milestone |
|---|---|---|---|
| Huy | Sat Jan 2, 23:59 | Kiên | M2 |

## 1. Goal

Create `docs/design/test-strategy.md`: what we test, how, and what must pass before merging. You have graded with the prototype, so you know where mistakes would really hurt.

## 2. Context files

| File | What to read | Why |
|---|---|---|
| `docs/requirements/requirements.md` | All of it, especially section 3, section 5 and the scenarios | This is what we test against |
| `AGENTS.md` | Decided technology and rules | Tools and layers |
| `tasks/03-skeleton-and-ci.md` | Section 5 | The checks Kiên is setting up |

## 3. Instructions

1. Before using AI, list the five mistakes that would do the most harm in a real grading session.
2. Paste the prompt into your agent.
3. Compare its risks with your list, and add what it missed.

The document needs:
- the levels of testing (unit, integration, browser, manual) and what each one covers here
- a table linking US-01 to US-20 to a test level
- a permission test table: every action in section 3, for every role, including someone from another course
- worked examples for averages, rounding and the caution sign, calculated by hand
- how each NFR is checked, and when
- how we test Canvas import and export with invented files in Canvas's format
- how we test the AI features (US-18 to US-20) with a fake Gemini service, so that automated tests never call the real one
- how we check the quality of real feedback drafts by hand, using invented groups (NFR-12)
- how we check tests written by AI
- what blocks a merge

```text
Read AGENTS.md, tasks/04-test-strategy.md and docs/requirements/requirements.md.
Show me an outline and the biggest risks you see first, and wait for my approval.
Then write docs/design/test-strategy.md with the content listed in section 3 of the task. Use requirement
IDs throughout. Do not invent requirements. Leave the expected values in the worked examples blank, because
I will calculate them by hand. Keep it realistic for five students finishing by January 10. Write no test code.
```

## 4. Limits

- Change only `docs/design/test-strategy.md` and the AI log.
- Use pytest, and the commands and 80% coverage limit from task 03.
- Invented student names only.

## 5. Check the result

| Check | How | Expected result |
|---|---|---|
| Nothing missing | Tick off US-01 to US-20 and NFR-1 to NFR-12 | Each appears with a way to test it |
| Average | Calculate 8.5, 8 and 6 by hand | 7.5 |
| Rounding | Calculate the average of 8, 8 and 7 by hand | 7.67 |
| Caution sign | Compare totals 8 and 6, then 8.5 and 6, out of 10 | No sign for a difference of 2; sign for 2.5 (BR-5) |
| What the AI receives | Compare your tests with BR-13 | Each AI feature has a test that checks exactly what is sent |
| Permissions | Compare your table with section 3 | Same answers, including BR-1 for instructors who grade |

Mistakes the agent is likely to make:
- Using "2 or more" instead of "more than 2" for the caution sign.
- Counting drafts in the average.
- Forgetting the instructor who is also a grader.
- Testing the exact words of an AI draft, which change every time. Test the rules around it instead (BR-12 to BR-14).

## 6. Make sure you understand it

1. Why isn't 80% coverage proof that the app is correct?
2. Which rule would you test first, and why?
3. How could a test written by AI pass while the code is wrong?

## 7. Hand back

- [ ] Work is on branch `design/test-strategy`, in small commits
- [ ] You ran every check in section 5 yourself
- [ ] You added an entry to `docs/ai-log.md`, including what the agent got wrong
- [ ] You opened a pull request, pasted in your check results, and asked Kiên to review
- [ ] You told Nam it is ready, and what is unfinished or uncertain
