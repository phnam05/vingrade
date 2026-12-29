# Security scans

First version, 29 December 2026, made by Nam with Claude Code. **No teammate has checked it.** Kiên checks it (task 21).

All scans ran on the code of branch `release/m4-m5-prep` on 29 December 2026. Repeat them before the release.

| Scan | Command | Result |
|---|---|---|
| Code, Ruff's security rules | `uv run ruff check .` (also in CI) | No findings. 7 places are excluded by hand with a comment: 3 in the app and 4 in tests |
| Code, Bandit 1.9.4 | `uvx bandit -r src` | 4 findings, 0 of high severity |
| Code and templates, Semgrep | `uvx semgrep scan --config p/python --config p/security-audit --config p/owasp-top-ten --metrics=off src` | 15 findings from 291 rules, in 76 files |
| Known vulnerabilities in libraries, pip-audit | `uv export --locked --no-emit-project -o requirements.txt`, then `uvx pip-audit -r requirements.txt --disable-pip` | None in 51 packages |
| Keys and passwords, detect-secrets | `uvx detect-secrets scan --all-files` | 3 findings in tests |

## What the findings mean

The agent judged these. **A person has to confirm each row.**

| Finding | Where | Agent's judgement | Confirmed by |
|---|---|---|---|
| Opening an address that could be a file (Bandit B310, Semgrep) | `data/gemini.py` | Not a problem: the address is a fixed `https` constant, not input | TO DO (Kiên) |
| Random numbers that can be guessed (B311) | `demo.py` | Not a problem: they choose invented marks. The demo passwords come from `secrets` | TO DO (Kiên) |
| Password in the code (B107, twice) | `web/account_routes.py` | False alarm: an empty form field | TO DO (Kiên) |
| Template value outside quotes (Semgrep, 12 times) | `comparison`, `group`, `group_edit`, `groups` and `rubric` pages | Not a problem: each one writes a fixed word, such as `checked` or `disabled` | TO DO (Kiên) |
| Template value in a link (Semgrep) | `new_link.html` | Not a problem: the address is made by the server from an ID | TO DO (Kiên) |
| Text that is not escaped (Semgrep) | `sheet.html` | Not a problem: only our own style sheet. Text from people is escaped, and tested | TO DO (Kiên) |
| Passwords (detect-secrets, 3 times) | `tests/` | Invented, used only in tests | TO DO (Kiên) |

**The scanners found no real problem. Reading found many.** A read-only review agent and tests that try to break the rules found the problems below. All are fixed, except where noted.

| Found by | Problem | Pull request |
|---|---|---|
| Review agent | An old password link still worked after the grader had joined another course | [11](https://github.com/phnam05/vingrade/pull/11) |
| Review agent | Two sign-ins or two links at the same moment could pass a check together | [9](https://github.com/phnam05/vingrade/pull/9) |
| Review agent | The access log would have contained the secret part of links | [9](https://github.com/phnam05/vingrade/pull/9) |
| Review agent | On a shared computer, one grader's open page could be saved under the next person's name | [14](https://github.com/phnam05/vingrade/pull/14) |
| Review agent | The Canvas file could give a mark to the wrong student when names are almost the same | [18](https://github.com/phnam05/vingrade/pull/18) |
| Review agent | A download during finalising could contain an old mark | [18](https://github.com/phnam05/vingrade/pull/18) |
| Review agent | **Open:** an instructor who also marks can see a final mark, reopen the group and then mark it | Needs a decision by the team |
| Review agent | **Open:** an instructor can sign in as a grader with a reset link they created. The app records who created the link | Follows from FR-17. Needs a decision by the team |

## Review by people

The course asks for a human review of AI-generated code. An agent cannot do this. Write down only what you really checked.

| Part | Reviewer | What was checked and found |
|---|---|---|
| Sign-in, sessions, links | TO DO (Kiên) | |
| `may_see_marks` and every page that uses it | TO DO (Huy) | |
| Uploaded and downloaded files | TO DO (Long) | |
| Finalising and feedback sheets | TO DO (Duy Anh) | |
| What is sent to Gemini | TO DO (Nam) | |
