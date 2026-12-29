# Task 04: check the test strategy

| For | Deadline | Reviewer | Milestone |
|---|---|---|---|
| Huy | Sat Jan 2, 23:59 | Kiên | M2 |

## 1. Goal

Make sure `docs/design/test-strategy.md` is right: what we test, how, and what must pass before merging. You have graded with the prototype, so you know where mistakes would really hurt.

It is already written and merged, made by Nam with Claude Code. **No teammate has checked it, so expect mistakes.** Two parts need you most: the five risks, which should match what you saw while grading, and the worked examples, which an AI calculated and no person has checked.

## 2. Context files

| File | What to read | Why |
|---|---|---|
| `docs/design/test-strategy.md` | All of it, **after steps 1 and 2** | The document you are checking |
| `docs/requirements/requirements.md` | All of it, especially section 3, section 5 and the scenarios | This is what we test against |
| `AGENTS.md` | Decided technology and rules | Tools and layers |
| `tasks/03-skeleton-and-ci.md` | Section 5 | The checks Kiên is setting up |

## 3. Instructions

1. **Before opening the document**, list the five mistakes that would do the most harm in a real grading session.
2. **Also before opening it**, calculate these by hand, without AI. BR-4 and BR-5 in the requirements give the rules. The maximum is 10 unless stated.

   | # | Calculate | Submitted totals |
   |---|---|---|
   | A1 | Average | 8.5, 8, 6 |
   | A2 | Average | 8, 6, and a draft of 9 |
   | A3 | Average | 8, 8, 7 |
   | A4 | Average | 7.25, 7 |
   | A5 | Average | 9 |
   | A6 | Average | none, only a draft of 7 |
   | T1 | Sum of the criterion scores | 2, 1.5, 1, 2, 0.5, 1.5 |
   | T2 | Sum of the criterion scores | 0, 0, 0, 0, 0, 0 |
   | C1 | Difference, and is there a caution sign? | 8.5, 8, 6 |
   | C2 | Difference, and is there a caution sign? | 8, 6 |
   | C3 | Difference, and is there a caution sign? | 8, 5.99 |
   | C4 | Difference, and is there a caution sign? | 15, 11 (maximum 20) |
   | C5 | Difference, and is there a caution sign? | 15, 10.5 (maximum 20) |
   | C6 | Difference, and is there a caution sign? | 9, and a draft of 5 |

3. Now open the document. Compare your risks with section 1 and your results with section 5. Write down every difference.
4. Compare the permission table with section 3 of the requirements, row by row.
5. Paste the prompt below into your agent. Decide yourself which of its findings are real.
6. Write your five risks, your results and your findings in a comment on [pull request 6](https://github.com/phnam05/vingrade/pull/6), as section 7 shows.

**Want to correct it yourself?** You need the GitHub invitation for this. Start a new branch from `main` called `review/m2-huy`, make your corrections, and open a new pull request. Otherwise your comment is enough, and Nam makes the change.

The document must have:
- the levels of testing (unit, integration, browser, manual) and what each one covers here
- a table linking US-01 to US-20 to a test level
- a permission test table: every action in section 3, for every role, including someone from another course
- worked examples for averages, rounding and the caution sign
- how each NFR is checked, and when
- how we test Canvas import and export with invented files in Canvas's format
- how we test the AI features (US-18 to US-20) with a fake Gemini service, so that automated tests never call the real one
- how we check the quality of real feedback drafts by hand, using invented groups (NFR-12)
- how we check tests written by AI
- what blocks a merge

```text
Read AGENTS.md, tasks/04-test-strategy.md, docs/requirements/requirements.md and docs/design/test-strategy.md.
I am checking this strategy and must be able to explain it. Do not edit any file yet.
List requirements with no test, tests that do not match their requirement, and permission table cells that
disagree with section 3 of the requirements. Quote both texts. Do not calculate the worked examples for me.
If something is fine, do not invent a problem.
```

## 4. Limits

- If you change files, change only `docs/design/test-strategy.md` and the AI log.
- Use pytest, and the commands and 80% coverage limit from task 03.
- Invented student names only.

## 5. Check the result

| Check | How | Expected result |
|---|---|---|
| Nothing missing | Tick off US-01 to US-20 and NFR-1 to NFR-12 | Each appears with a way to test it |
| Worked examples | Compare your own results from step 2 with section 5 | The same, or you explain which one is wrong |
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

- [ ] You ran every check in section 5 yourself
- [ ] You wrote a comment on [pull request 6](https://github.com/phnam05/vingrade/pull/6), using the form below
- [ ] Your comment has your five risks and your results from step 2
- [ ] You told Nam it is ready

The pull request is already merged, but you can still comment on it. Write in English or Vietnamese:

```text
Task and part:
What I checked:
What I found (quote the text, say what is wrong, suggest a fix):
What I am not sure about:
AI I used, and what it got wrong (or "none"):
```

Found nothing wrong? That is a valid result. Say exactly what you checked. Nam uses your comment for the contribution statement and the AI log, so write only what you really did.
