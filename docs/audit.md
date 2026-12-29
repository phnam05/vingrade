# Licence, privacy and responsible-AI audit

First version, 29 December 2026, made by Nam with Claude Code. **No teammate has checked it.** To be completed for M5. Nothing here is legal advice.

## 1. Licences

Libraries that we chose. The full list with all versions is in `uv.lock`; `uv run --with pip-licenses pip-licenses` shows the licences.

| Library | Version | Licence | Used for |
|---|---|---|---|
| alembic | 1.20.1 | MIT | Database migrations |
| argon2-cffi | 25.1.0 | MIT | Password hashes |
| FastAPI | 0.170.1 | MIT | Web framework |
| Jinja2 | 3.1.6 | BSD-3-Clause | Pages |
| psycopg | 3.3.11 | LGPL-3.0 | Connection to PostgreSQL |
| python-multipart | 0.0.37 | Apache-2.0 | Forms and uploads |
| SQLAlchemy | 2.1.10 | MIT | Database access |
| uvicorn | 0.58.0 | BSD-3-Clause | Web server |
| PostgreSQL | 16 | PostgreSQL Licence | Database |
| pytest, pytest-cov, mypy, Ruff | see `uv.lock` | MIT | Checks (development only) |
| pixeltable-pgserver | 0.7.2 | Apache-2.0 | Private database (development only) |
| Playwright | 1.66.1 | Apache-2.0 | Browser tests (development only) |
| axe-core, through axe-playwright-python | 0.1.10 | MPL-2.0 and MIT | Accessibility scan (development only) |
| httpx2 | 2.18.4 | BSD-3-Clause | Test client (development only) |

- **psycopg (LGPL-3.0)** is the only library of the running app with a licence that asks for more. We use it unchanged, as a separate package that can be replaced, so our own code does not have to use the same licence. Keep its licence text when the container image is shared.
- Colours, level buttons, saving, timer and the Canvas rules come from Nam's own grading prototype. Each pull request says what was reused.
- **TO DO (team):** choose a licence for VinGrade and add the file `LICENSE`. Without one, nobody else may use the code.

## 2. Privacy

| Data | Why | Who sees it | Kept |
|---|---|---|---|
| Name and email of instructors and graders | Sign-in, and to show who marked | People of the same course | Until the team deletes it in the database. The app cannot delete a course or an account |
| Names and IDs of students | Groups, and matching with Canvas | People of the same course | Until the team deletes it in the database. The app cannot delete a course or an account |
| Marks and comments | The purpose of the app | According to BR-1 | The history cannot be changed, on purpose |
| Gradebook file from Canvas | To fill in one column | The instructor who uploads it | Not stored |
| Password | Sign-in | Nobody: only a hash is stored | Until it is changed |
| Text sent to Google's Gemini | Feedback drafts, class summary, rubric | Google | We ask Google not to store it (`store: false`). On the free tier, Google says that content is used to improve its products |

- The repository, tests and demo use invented data only.
- Students have no account. They cannot see or correct their data in the app; they have to ask the instructor.
- **Before real use:** a paid Gemini tier or no AI, an agreement of the university, a rule for how long data is kept, and a way to delete a course. Under Vietnam's personal data protection rules and similar laws, marks linked to names are personal data. TO DO (team): check the rules of VinUni.

## 3. Responsible AI

| Question | Answer |
|---|---|
| What does the AI decide? | Nothing. It writes drafts. It never gives, suggests or changes a mark (BR-12) |
| Who is responsible? | The instructor, who reads, edits and approves every text |
| Can a text be checked? | Each sentence of a feedback draft shows the notes it is based on, and a sentence without a source is marked. A source does not prove that the sentence is right |
| How good are the drafts? | **Not measured yet.** The goal is 90% supported sentences in 5 invented groups (NFR-12). TO DO (Nam and one more person) |
| Could it be unfair? | It could write more kindly or in more detail for groups with longer notes, or for notes in English. TO DO: compare drafts from English and Vietnamese notes |
| Do students know? | Not from the app. TO DO (team): should a feedback sheet say that AI helped to write it? |
| What if the AI is not available? | Everything else works |
| Grader comparison | It is not AI, but it judges people. The page says that it is a guide, not a verdict (BR-11) |
