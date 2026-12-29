---
name: verify-story
description: Collects the evidence that a VinGrade user story works before its pull request is opened. Use when a story (US-xx) has been written and needs to be verified, or when someone asks whether a story is done.
---

# Verify a story

Goal: evidence that the story works, which a teammate can repeat. "The tests pass" is not enough, because an AI may have written both the code and the tests.

Work through the steps in order. Report real output. Never change a test to make it pass.

## 1. Compare the tests with the requirement

Open the story in `docs/requirements/requirements.md`. Make a table with every scenario and the test that covers it. Read the expected values in the scenario, not in the code. A scenario without a test, or without a recorded manual check, is a gap: write the test.

For each new action, check that there is a permission test for every person in section 4 of the test strategy (`docs/design/test-strategy.md`): instructor, grader, someone from another course, and someone who is not signed in.

## 2. Run the checks

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy src
uv run pytest --cov=vingrade --cov-fail-under=80
uv run coverage report --include="*/grading/*" --fail-under=100
```

## 3. Break the rules on purpose

Choose the three to eight lines where a mistake would do the most harm: limits (`<` or `<=`), permission checks, and what is included in a sum. Break them one at a time:

```bash
uv run python .claude/skills/verify-story/break_rule.py src/vingrade/grading/FILE.py "old text" "new text" tests/test_FILE.py
```

"NOTICED" is good. "NOT NOTICED" means that a test is missing: write it, then run the command again. The script always restores the file. Check with `git diff` that nothing is left behind.

## 4. Use it in a real browser

Start the app with `uv run vingrade dev` and go through the scenarios as the person in the story. Look at the pages. Use invented names only.

## 5. Ask for a permission review

Give the `permission-reviewer` subagent the story numbers and the changed files. Check each finding yourself in the code before changing anything: it can be wrong. For a real problem, first write a test that fails, then correct the code.

## 6. Record what happened

Add an entry to `docs/ai-log.md`: what was checked, what was wrong, and how the instructions were refined. Include mistakes; they are useful evidence. Leave "Teammate's check" as TO DO. Never write that a person checked something unless they said so.
