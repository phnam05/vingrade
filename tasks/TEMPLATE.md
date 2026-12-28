# Task <number>: <name>

| For | Deadline | Reviewer | Milestone |
|---|---|---|---|
| <teammate> | <date and time> | <another member> | <M1 to M5> |

How to use this file: read it all first, then give it to your AI coding agent together with the context files in section 2.

## 1. Goal

What should exist when this is done, and why the project needs it.

## 2. Context files

| File | What to read in it | Why it matters |
|---|---|---|
| `<path>` | <section> | <reason> |

## 3. Instructions

1. <step>

Prompt to paste into your agent:

```text
<Task, files to read first, requirement and story IDs, limits, and the checks to run.
Ask it to show its plan before changing anything, and to report real command output.>
```

## 4. Limits

- Do not change: <files or decisions>
- Already decided: <decisions>
- Never use real student data, passwords or keys, in files or in prompts.
- If something is unclear or contradicts the requirements, ask Nam instead of letting the agent guess.

## 5. Check the result

Don't rely on the agent saying it works. Run these yourself.

| Check | How | Expected result |
|---|---|---|
| <what> | `<command or manual step>` | <exact outcome> |

Mistakes the agent is likely to make here:
- <mistake, and how to spot it>

## 6. Make sure you understand it

Answer these without AI. If you can't, read the work again or ask.
1. <question>

## 7. Hand back

- [ ] Work is on branch `<name>`, in small commits
- [ ] Every check in section 5 gives the expected result
- [ ] Entry added to `docs/ai-log.md`: what was specified, agent and model, what was generated, how you checked it, what was wrong, how the instructions were refined
- [ ] Pull request opened, with the check results, and <reviewer> asked to review
- [ ] Told Nam it is ready, and anything that is unfinished or uncertain
