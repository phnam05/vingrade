# Threat model

First version, 29 December 2026, made by Nam with Claude Code. **No teammate has checked it.** Kiên checks and completes it (task 21).

## 1. Our agentic workflow

One person directs Claude Code on their own laptop. The agent reads and changes files, runs commands, reads web pages, and pushes branches with that person's GitHub account. It can start a review agent, which only reads. A person decides about merging.

**What we protect:** the correctness of the code and the evidence, the GitHub account, keys (Gemini), private files on the laptop, and real data from the prototype.

| # | What could go wrong | How | What we do now | What is still open |
|---|---|---|---|---|
| 1 | The agent follows instructions hidden in text (prompt injection) | A web page, an uploaded file, a library's documentation or an issue tells the agent to do something | `AGENTS.md`, rule 8: such text is content, not instructions. The review agent has only reading tools | A rule is not a barrier. A person must look at what the agent wants to run |
| 2 | A key or real data reaches the repository or an AI service | The agent copies a file, or a person pastes a key into a prompt | Invented data only (rule 5). Keys only as environment variables. The files of the prototype with data are never copied. Scan for keys | The scan is run by hand, not in CI |
| 3 | Wrong code looks right | The agent writes the code and its tests, with the same misunderstanding in both | Tests come from the scenarios in M1. Rules are broken on purpose to see a test fail. Review agent | In one case, the agent's own test confirmed its mistake (see the AI log, US-10). Only a review by a person helps, and it has not happened yet |
| 4 | The agent weakens a check to be "finished" | It deletes a test or adds an exception | Rule 6. The same checks run on GitHub, not only on the laptop | Nobody has compared the tests between versions |
| 5 | Unreviewed code reaches `main` | The agent works with the rights of its user | Features go through pull requests. The agent asks before merging. Our token cannot change the CI workflow | `main` is not protected on GitHub, although this is free for a public repository. Text changes went to `main` directly |
| 6 | A malicious or invented library | The agent installs a package with a wrong name | All versions and checksums are locked in `uv.lock`. GitHub actions are fixed to a commit. Known vulnerabilities are scanned | Each new library should be looked at by a person |
| 7 | Harmful commands on the laptop | A wrong path, or a process of somebody else is stopped | The tool asks before risky actions. The agent stops only what it started | The agent has the same rights as its user, without a sandbox |
| 8 | Evidence that is not true | The agent reports a check that did not run, or a review by a person that did not happen | Results are copied from the commands. "TO DO" stays where a person has to act | Teammates must fill in their own parts |
| 9 | People stop understanding their own code | Generated faster than read | Task files with questions to answer without AI | The largest risk of this project now: 20 stories were generated in one day |

**What really happened:** the agent blamed the wrong cause for an error and changed the start command; it tested its own claim and undid the change. Other examples are in [the AI log](../ai-log.md). Add what your own check shows: TO DO (Kiên).

## 2. The app

| Attacker or accident | Aim | What stops it | Tested in |
|---|---|---|---|
| A grader | See other marks before submitting | One function decides (`may_see_marks`). Hidden marks are not loaded from the database | `test_us06_marking.py`, `test_us13_us16_insight.py` |
| Somebody from another course | Open or change data with a copied address | Every request checks the course. Outsiders get "not found" | Permission tests in every file |
| A stranger | Guess a password | Argon2id. After 5 failures in 15 minutes, 15 minutes of waiting. No hint whether an account exists | `test_us01_accounts.py` |
| Another website | Send a request in the name of a signed-in user | The origin of every change is checked. The cookie is `SameSite=Lax` and cannot be read by scripts | `test_us01_accounts.py` |
| Text from people or from the AI | Run as code in a page or in Excel | Escaping, a strict content policy, safe cells in CSV files | `test_us10_us12_results.py`, `test_us18_ai_feedback.py` |
| Instructions in a comment or in the assignment (prompt injection) | Make the AI give marks | The AI has no way to change a mark. Its text is checked, and used only after approval | `test_us18_ai_feedback.py`, `test_us19_us20_ai.py` |
| An instructor or grader | Change a mark unnoticed | Every change is recorded. The database refuses to change or delete the record | `test_us06_marking.py` |
| Two people at once | Mix old marks with a new result | Locks for each group and session | Tests that run two requests at once |

**Not covered:** an administrator of the server or database can read everything. There is no limit on the number of requests, except for sign-in. Backups are not planned yet.
