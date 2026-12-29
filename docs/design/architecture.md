# Architecture and UML design

Milestone 2 · First version, 29 December 2026, made by Nam with Claude Code. To be checked and completed by Long (task 02).

This document says how VinGrade is built and why. IDs such as BR-1 and US-07 refer to [the requirements](../requirements/requirements.md).

## 1. Overview

VinGrade is one Python application with one PostgreSQL database. The code has three layers, and each layer has one job.

```mermaid
flowchart TB
    browser["Browser<br/>pages, autosave, timer"]
    subgraph app["VinGrade application"]
        web["web<br/>routes and pages"]
        grading["grading<br/>rules and permission checks"]
        subgraph data["data"]
            repos["Repositories<br/>database access"]
            gemini["Gemini adapter"]
        end
    end
    db[("PostgreSQL")]
    api["Gemini Flash API<br/>outside service"]

    browser -->|HTTPS| web
    web -->|calls| grading
    grading -->|uses, through interfaces| repos
    grading -->|uses, through an interface| gemini
    repos --> db
    gemini -->|HTTPS| api
```

| Layer | Does | Does not |
|---|---|---|
| `web` | Reads the request, finds out who is signed in, calls `grading`, and shows a page or file | Decide who may see something, calculate marks, or query the database |
| `grading` | Checks permission, applies the rules (BR-1 to BR-15), and calculates totals and averages | Know about web pages, SQL or Gemini's format |
| `data` | Loads and saves objects, and talks to Gemini | Decide who may do something |

**How the layers are connected.** `grading` describes what it needs as interfaces, such as "load this group's marks". `data` provides the real versions. `grading` therefore never imports `data` or FastAPI, and its rules can be tested without a database. The start-up code in `web` connects the pieces.

**Canvas** is not in the diagram because there is no connection to it. The instructor uploads and downloads files (US-04, US-12).

## 2. Main objects

The diagrams show the important fields only. The first one covers setup, the second one grading.

```mermaid
classDiagram
    class User {
        email
        name
        password_hash
    }
    class AccountLink {
        purpose: activate or reset
        token_hash
        expires_at
        used_at
    }
    class Membership {
        role: instructor or grader
    }
    class Course {
        name
    }
    class GradingSession {
        name
        presentation_limit
        qa_limit
    }
    class GraderAssignment
    class Rubric
    class Criterion {
        name
        max_points
        position
    }
    class Level {
        points
        description
    }
    class Group {
        name
        position
        presentation_limit: optional
        qa_limit: optional
    }
    class Student {
        name
        canvas_id: optional
    }

    User "1" --> "0..*" AccountLink
    User "1" --> "0..*" Membership
    Course "1" --> "1..*" Membership
    Course "1" *-- "0..*" GradingSession
    GradingSession "1" *-- "0..*" GraderAssignment
    Membership "1" --> "0..*" GraderAssignment
    GradingSession "1" *-- "0..1" Rubric
    Rubric "1" *-- "1..*" Criterion
    Criterion "1" *-- "1..*" Level
    GradingSession "1" *-- "0..*" Group
    Group "1" *-- "0..*" Student
```

- **A role belongs to a membership, not to a user** (FR-2). Someone can be an instructor in course A and a grader in course B.
- **A grader assignment** says who marks in a session. An instructor marks only if they have one. That is how the app knows when BR-1 applies to them.
- **Time limits** are on the session. A group can have its own limit, which replaces the session's (FR-23).
- **Position** is the presentation order (FR-5, FR-6). The next group is the one with the next position (US-17).

```mermaid
classDiagram
    class Group {
        name
    }
    class User {
        name
    }
    class Mark {
        state: draft or submitted
        overall_comment
        submitted_at
    }
    class CriterionScore {
        points: optional
        comment
    }
    class Result {
        state: grading or finalised
        final_comment
        change_reason
    }
    class FinalScore {
        points
    }
    class HistoryEntry {
        action
        old_values
        new_values
        reason
        created_at
    }
    class FeedbackDraft {
        state: waiting or approved
        created_at
    }
    class DraftSentence {
        text
        kind: strength or improvement
    }
    class SourceNote {
        text_copy
    }
    class Criterion {
        name
    }

    Group "1" *-- "0..*" Mark
    User "1" --> "0..*" Mark : gives
    Mark "1" *-- "0..*" CriterionScore
    Criterion "1" --> "0..*" CriterionScore
    Group "1" *-- "1" Result
    Result "1" *-- "0..*" FinalScore
    Criterion "1" --> "0..*" FinalScore
    Group "1" --> "0..*" HistoryEntry
    User "1" --> "0..*" HistoryEntry : causes
    Group "1" *-- "0..*" FeedbackDraft
    FeedbackDraft "1" *-- "1..*" DraftSentence
    FeedbackDraft "1" *-- "1..*" SourceNote
    DraftSentence "0..*" --> "0..*" SourceNote : based on
```

- **One mark per person per group.** The database refuses a second one.
- **The final scores are separate from the graders' marks**, so finalising never changes what a grader gave (US-09).
- **Totals and averages are calculated when needed, not stored**, so they cannot become out of date (BR-4).
- **A draft keeps a copy of the notes it was made from.** The instructor still sees the right source if a grader edits a note later (BR-14).
- **History entries are only ever added.** The app has no function to edit or delete them (US-11).
- **The class summary and rubric suggestion are not stored.** The summary is shown on the page. A suggested rubric fills the normal rubric form and is saved only when the instructor approves it (US-19, US-20).

## 3. A grader opens a group (US-07)

```mermaid
sequenceDiagram
    actor G as Grader
    participant W as web
    participant R as grading
    participant D as data
    G->>W: Open group 7
    W->>R: view_group(user, group 7)
    R->>D: Load the user's role, grader assignment and own mark
    D-->>R: Role, assignment, own mark
    alt No role in this course, or a grader who is not assigned to this session
        R-->>W: Refused
        W-->>G: Not found
    else Assigned to mark, own mark not submitted
        R->>D: Count submitted marks
        D-->>R: 1
        R-->>W: Own draft, and "1 submitted"
        W-->>G: Marking form without other marks
    else Assigned and own mark submitted, or an instructor who is not assigned
        R->>D: Load submitted marks
        D-->>R: Submitted marks
        R->>R: Calculate totals and average
        R-->>W: Submitted marks and average
        W-->>G: All submitted marks and the average
    end
```

In the second case, the other marks are **never loaded**. They cannot reach the browser by accident, not even hidden in the page (NFR-1).

An instructor who is assigned to mark follows the same path, so they are also blocked until they submit. An instructor who is not assigned goes straight to the last case (US-08).

A grader who was removed from the session is refused, even if they submitted a mark before. The mark still counts in the average (BR-15).

Every page that shows marks uses the same check: the change history, the grader comparison and the feedback draft too (BR-1).

## 4. A grader changes a submitted mark (US-11)

All of this happens in one database transaction, which means that either everything is saved or nothing is (NFR-4):

1. `grading` checks that the user is assigned to mark and owns the mark.
2. `data` locks the group's result, so that nobody can finalise the group at the same moment.
3. `grading` checks that the group is not finalised and that every criterion still has a score (BR-3).
4. `data` saves the new scores.
5. `data` adds a history entry with the person, the time, and the old and new scores.

If step 5 fails, step 4 is undone.

## 5. An AI feedback draft, from request to approval (US-18)

```mermaid
sequenceDiagram
    actor I as Instructor
    participant W as web
    participant R as grading
    participant D as data
    participant A as Gemini adapter
    participant X as Gemini Flash API
    I->>W: Ask for a feedback draft
    W->>R: request_draft(user, group 7)
    R->>R: Check permission (BR-1)
    alt Not allowed
        R-->>W: Refused
    else Allowed
        R->>D: Load criteria and submitted comments
        D-->>R: Criteria and comments
        alt No comments
            R-->>W: No notes to use, nothing is sent
        else Comments found
            R->>A: Criteria and numbered notes, no marks or grader names
            A->>X: Request with a time limit
            alt No answer, or an unusable one
                A-->>R: Service unavailable
                R-->>W: No draft, write the comment yourself
            else Answer received
                X-->>A: Sentences with note numbers
                A-->>R: Sentences with note numbers
                R->>R: Mark sentences without a valid note number
                R->>D: Save as a waiting draft
                R-->>W: Draft with its sources
            end
        end
    end
    W-->>I: Show the draft or the message
    I->>W: Edit and approve
    W->>R: approve_draft(user, draft, edited text)
    R->>R: Check permission again, and that the group is not finalised
    R->>D: Save the text as the final comment
```

- Nothing the AI writes becomes the final comment before the last step (BR-12). If a waiting draft exists and there is no final comment, finalising is refused.
- The app adds no names or marks to the request (BR-13). It cannot stop a grader from typing a name in a comment, which is one more reason to use invented data only (NFR-3).
- A valid note number proves only that the note exists, not that the sentence is true to it (BR-14). The instructor has to read it.
- No database transaction stays open while the app waits for Gemini, so a slow answer does not block the graders.

The class summary and rubric suggestion use the same adapter in the same way. The summary sends the criteria, and the final scores and comments of finalised groups as codes such as `G1`. The rubric suggestion sends only the brief. Neither has a way to save a mark or a rubric.

## 6. The states of a group's result (BR-6)

```mermaid
stateDiagram-v2
    [*] --> Grading
    Grading --> Finalised: instructor finalises
    Finalised --> Grading: instructor reopens with a reason
```

| Change | Allowed when |
|---|---|
| Grading to Finalised | At least one mark is submitted, there is a final comment, and the instructor has submitted their own mark if they are assigned to mark. If someone has not submitted, the instructor is warned and must confirm (BR-9). A mark that differs from the average needs a reason (US-09) |
| Finalised to Grading | The instructor gives a reason. Graders can revise their marks again |

Both changes add a history entry (FR-13).

## 7. Design patterns

### Policy: one place decides what a person may see

- **Problem here:** BR-1 covers the group page, history, comparison and AI drafts. If each page had its own check, one forgotten check would show hidden marks.
- **Why it fits:** one policy in `grading` answers "what may this person see of this group?", and every feature asks it. We test it once, for every role (NFR-1).
- **Simpler option rejected:** an `if` in each route. It is easy to forget, and a page that only hides marks still sends them to the browser.

### Repository with a unit of work: rules do not know the database

- **Problem here:** a mark and its history entry must be saved together (NFR-4), and the rules must be testable without a database.
- **Why it fits:** a repository loads and saves objects. The unit of work groups several saves into one transaction. Tests of the rules can use simple in-memory versions.
- **Simpler option rejected:** SQL inside the rules. Each function would have to remember its own transaction, and every test would need a database.

### Adapter: Gemini behind our own interface

- **Problem here:** Gemini can be slow, unavailable or replaced, and automated tests must never call it.
- **Why it fits:** `grading` asks for "a draft from these notes" and does not know who writes it. The Gemini adapter translates the request. Tests use a fake one with fixed answers.
- **Simpler option rejected:** calling Gemini directly from the feature. Tests would need the internet and a key, and Gemini's format would spread through our code.

**Considered and not used:** the State pattern for results. With two states and two changes, an ordinary field and two functions are easier to read.

## 8. Design decisions

| # | Decision | Reason | Serves |
|---|---|---|---|
| 1 | One application, not several services | Five students, two weeks, and one deployment | NFR-11 |
| 2 | A grader is assigned to a session, not to single groups | US-02 adds a grader "for its grading session" | FR-3, BR-9 |
| 3 | Scores are exact decimals, rounded half up only when shown or exported | Python's normal `round()` and floating-point numbers can give a different last digit | BR-4 |
| 4 | Pages save drafts with a small script that keeps trying after a lost connection | The rest of the page can stay plain HTML | NFR-5, US-06 |
| 5 | The timer runs in the browser, with limits from the server | It does not need the connection, and it needs no shared clock | US-17 |
| 6 | A refused request to another course gets "not found" | It does not reveal that the course exists | NFR-1 |
| 7 | Sign-in uses a random session ID in a cookie that scripts cannot read, stored in the database | The app can end a sign-in at once, for example after a password reset | NFR-2 |
| 8 | SQLAlchemy for database access, Alembic for database changes, Jinja2 for pages | Common, well-documented choices for FastAPI that check types. Nam agreed on 29 December | NFR-10 |

## 9. Questions that came up while designing

Nam decided these on 29 December, and M1 version 1.3 includes them. **Long checks them** and tells Nam about any disagreement.

1. **Can an instructor look at the marks and then start grading?** Yes. The app does not block it, because the instructor is trusted with the results (M1, section 8). BR-1 still applies from the moment they are assigned to mark.
2. **Can graders change during a session?** Yes, at any time (BR-15). Removing a grader deletes the assignment, not their submitted marks. A new grader cannot mark a finalised group unless it is reopened.
3. **What if rounded criterion scores do not add up to the final mark?** The app calculates from the exact scores and adds a short note to the feedback sheet (BR-10).
4. **What happens to a waiting AI draft if a grader changes a comment?** The draft is kept, and the instructor is told that the notes have changed (US-18). The app compares the current comments with the copies saved in the draft.
5. **What kind of file is a feedback sheet?** A page that prints well. PDF only if time allows.
6. **Is one timer per browser enough?** Yes. It is a small button on the marking page, as in the prototype.
