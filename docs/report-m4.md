# Milestone report: M4, security

COMP5320 Advanced Software Engineering, Track A · First version, 29 December 2026, made by Nam with Claude Code. **No teammate has checked it.** Replace every "TO DO" before submitting, and repeat the scans on the final code.

## 1. What M4 delivers

| Required item | What we have | Status |
|---|---|---|
| SAST | [Scans of our code, libraries and keys](security/sast.md) | Run on 29 December. To be repeated |
| Human review of AI-generated code | A table with one part of the code for each member | **TO DO: not started** |
| Threat model of our agentic workflow | [Nine threats, and eight for the app](security/threat-model.md) | First version. TO DO (Kiên): check |
| Fixes applied | Section 4 | 13 problems corrected, two open decisions |

## 2. Scans

| Tool | What it checks | Result |
|---|---|---|
| Ruff, security rules | Our code, also in CI | No findings, with 7 marked exceptions |
| Bandit | Our code | 4 findings, none of high severity |
| Semgrep | Our code and pages | 15 findings |
| pip-audit | Known vulnerabilities in 51 packages | None |
| detect-secrets | Keys and passwords | 3 invented passwords in tests |

The agent judged every finding as harmless and gave a reason for each. TO DO (Kiên): confirm or reject each one in [the table](security/sast.md#what-the-findings-mean).

**The scanners found no real problem, but reading the code did.** Scanners look for dangerous functions. They do not know that a grader must not see a mark, so they cannot find a broken rule of our own.

## 3. Review by people

TO DO: who read which part, what they found, and the pull request with the correction. The parts are listed in [the scan report](security/sast.md#review-by-people).

## 4. Problems found and corrected

A review agent that can only read found 13 problems that are now corrected. These are the most important ones:

| Problem | Correction |
|---|---|
| Two sign-ins or password links at the same moment could pass a check together | Requests about one account wait for each other |
| Secret parts of links were written to the server's log | They are no longer logged |
| A password link still worked after the grader had joined another course | Joining a course ends old links |
| On a shared computer, one grader's page could be saved under the next person's name | The page names its owner, and the server compares it |
| Two removals at the same moment could leave a grader in the course | Removals wait for each other |
| An error message named a grader who only had a private draft | The message no longer gives the name |
| The Canvas file could give a mark to the wrong student | Unclear matches get no mark |
| A download during finalising could contain an old mark | Downloads wait until finalising is done |
| A name with a semicolon could become a formula in a spreadsheet | Every cell is quoted |

**Open, needs a decision by the team:**

1. An instructor who also marks can see a final mark, reopen the group and then mark it. TO DO: decision.
2. An instructor can sign in as a grader with a password link they made themselves. The app records who made the link. TO DO: is that enough?

## 5. Threats of working with an agent

The four that matter most for us, from [the threat model](security/threat-model.md):

| Threat | What we do | What is left |
|---|---|---|
| Wrong code looks right, because the same agent wrote the tests | Tests from the requirements, deliberate mistakes, a second agent that only reads | It happened once: the agent's own test confirmed its mistake. A person has to read the code |
| People stop understanding their code | Task files with questions to answer without AI | The largest risk: 20 stories were made in one day |
| Hidden instructions in files or web pages | Rule 8 of `AGENTS.md`, and a review agent without tools for changes | A rule is not a barrier |
| Evidence that is not true | Results are copied from the commands. "TO DO" stays until a person has acted | Teammates have to fill in their own parts |

## 6. What is not covered

- An administrator of the server can read everything. Only sign-in limits the number of attempts. Backups are not planned yet.
- `main` is not protected on GitHub. The team chose this. GitHub could protect it for free, because the repository is public.
- The scans run by hand, except Ruff.

## 7. Contributions

See [the statement for M4](contributions/m4.md). Each member writes their own row.
