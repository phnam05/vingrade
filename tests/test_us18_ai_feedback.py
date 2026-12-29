"""US-18: turn graders' notes into a feedback draft. No test calls a real AI service (NFR-3)."""

import html
import json
import logging
import urllib.request
from collections.abc import Callable, Sequence
from http.client import IncompleteRead
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx2 import Response

from conftest import Setup
from vingrade.data.gemini import GeminiAssistant
from vingrade.data.stand_ins import NoAssistant, PracticeAssistant
from vingrade.grading.errors import AiUnavailableError
from vingrade.grading.models import (
    Criterion,
    DraftState,
    FeedbackDraft,
    Group,
    Note,
    Sentence,
    SentenceKind,
)
from vingrade.web.app import create_app
from vingrade.web.settings import Settings

GOOD, BETTER = SentenceKind.STRENGTH, SentenceKind.IMPROVEMENT


class FakeAssistant:
    """Gives a fixed answer, and remembers what it was sent."""

    def __init__(self) -> None:
        self.answer: list[Sentence] = []
        self.requests: list[tuple[Sequence[Criterion], Sequence[Note]]] = []
        self.meanwhile: Callable[[], object] = lambda: None

    def draft_feedback(
        self, criteria: Sequence[Criterion], notes: Sequence[Note]
    ) -> list[Sentence]:
        self.requests.append((criteria, notes))
        self.meanwhile()
        return self.answer


@pytest.fixture
def ai(app: FastAPI) -> FakeAssistant:
    app.state.assistant = FakeAssistant()
    assistant: FakeAssistant = app.state.assistant
    return assistant


@pytest.fixture
def criteria(setup: Setup) -> list[Criterion]:
    return setup.world.rubric(setup.session, 5, 5)


@pytest.fixture
def group(setup: Setup, criteria: list[Criterion], ai: FakeAssistant) -> Group:
    """Group 7 with notes. The fake answer has three sentences, and one has no valid source."""
    group = setup.world.group(setup.session, 7, "Linh", "An")
    setup.world.mark(group, setup.duc, "4", "4", notes=("clear slides", ""), comment="nice pace")
    setup.world.mark(group, setup.lan, "3", "2", notes=("text too small", "proof unclear"))
    ai.answer = [
        Sentence("Your slides were clear.", GOOD, criteria[0].id, (0,)),
        Sentence("Explain the proof step by step.", BETTER, criteria[1].id, (2,)),
        Sentence("Your voice was lovely.", GOOD, None, (9, -1)),
    ]
    return group


def ask(setup: Setup, group: Group, who: str = "mai") -> Response:
    return setup.as_(who).post(f"/groups/{group.id}/draft")


def page_of(setup: Setup, group: Group, who: str = "mai") -> str:
    return html.unescape(setup.as_(who).get(f"/groups/{group.id}").text)


def waiting(setup: Setup, group: Group) -> FeedbackDraft | None:
    with setup.world.uow() as uow:
        return uow.drafts.waiting(group.id)


def approve(setup: Setup, group: Group, text: str = "Well done.", who: str = "mai") -> int:
    draft = waiting(setup, group)
    address = f"/groups/{group.id}/draft/{draft.id if draft else uuid4()}/approve"
    return setup.as_(who).post(address, data={"text": text}).status_code


def finalise(setup: Setup, group: Group, comment: str) -> Response:
    fields = {"basis": "average", "comment": comment}
    return setup.as_("mai").post(f"/groups/{group.id}/finalise", data=fields)


def final_comment(setup: Setup, group: Group) -> str | None:
    with setup.world.uow() as uow:
        result = uow.results.result(group.id)
        return result.final_comment if result else None


# --- The scenarios of US-18 ---


def test_turn_notes_into_a_draft(setup: Setup, group: Group, criteria: list[Criterion]) -> None:
    with setup.world.uow() as uow:
        before = [(m.id, [s.points for s in m.scores]) for _, m in uow.marks.submitted(group.id)]

    assert ask(setup, group).status_code == 303

    page = page_of(setup, group)
    for text in (
        "<h3>C1</h3>",
        "<h3>C2</h3>",
        "<h3>Overall</h3>",
        "Explain the proof step by step",
    ):
        assert text in page
    assert "C1\nStrengths: Your slides were clear.\n\nC2\nTo improve: Explain the proof" in page
    with setup.world.uow() as uow:
        after = [(m.id, [s.points for s in m.scores]) for _, m in uow.marks.submitted(group.id)]
    assert after == before
    assert final_comment(setup, group) is None


def test_see_where_a_sentence_came_from(setup: Setup, group: Group) -> None:
    ask(setup, group)

    part = page_of(setup, group).split("Explain the proof step by step.")[1].split("</details>")[0]

    assert "<li>proof unclear</li>" in part
    assert "clear slides" not in part


def test_flag_a_sentence_without_a_source(setup: Setup, group: Group) -> None:
    ask(setup, group)

    page = page_of(setup, group)

    assert page.count("no source</span>") == 1
    assert "no source" in page.split("Your voice was lovely.")[1].split("</summary>")[0]


def test_approve_a_draft(setup: Setup, group: Group) -> None:
    ask(setup, group)

    assert approve(setup, group, "Well done.\r\nPractise the proof.") == 303

    assert final_comment(setup, group) == "Well done.\nPractise the proof."
    assert waiting(setup, group) is None
    assert finalise(setup, group, "Well done.").status_code == 303


def test_do_not_use_an_unapproved_draft(setup: Setup, group: Group) -> None:
    ask(setup, group)

    answer = finalise(setup, group, " ")

    assert answer.status_code == 400
    assert "Approve the feedback draft, or write your own comment." in answer.text
    assert "Your slides were clear." not in (final_comment(setup, group) or "")
    assert finalise(setup, group, "My own words").status_code == 303


def test_notes_change_while_a_draft_is_waiting(
    setup: Setup, group: Group, criteria: list[Criterion]
) -> None:
    ask(setup, group)
    message = "notes have changed since this draft was made"
    assert message not in page_of(setup, group)
    fields = {f"points-{one.id}": "4" for one in criteria} | {"submit": "yes"}
    fields |= {f"comment-{criteria[0].id}": "very clear slides", "overall": "nice pace"}

    assert setup.as_("duc").post(f"/groups/{group.id}/mark", data=fields).status_code == 303

    page = page_of(setup, group)
    assert message in page
    assert "<li>clear slides</li>" in page  # still the note that the draft was made from


def test_no_notes_to_work_from(setup: Setup, criteria: list[Criterion], ai: FakeAssistant) -> None:
    group = setup.world.group(setup.session, 8)
    setup.world.mark(group, setup.duc, "4", "4", notes=(" ",))
    setup.world.mark(group, setup.lan, "4", draft=True, notes=("a private draft",))

    answer = ask(setup, group)

    assert answer.status_code == 400
    assert "There are no notes to use" in answer.text
    assert ai.requests == []


def test_continue_when_the_ai_service_is_unavailable(
    setup: Setup, group: Group, app: FastAPI
) -> None:
    app.state.assistant = NoAssistant()

    answer = ask(setup, group)

    assert answer.status_code == 503
    assert "No draft could be made" in answer.text
    assert finalise(setup, group, "My own words").status_code == 303


def test_hide_comments_from_an_instructor_who_is_also_grading(
    setup: Setup, group: Group, ai: FakeAssistant
) -> None:
    ask(setup, group)
    setup.as_("mai").post(f"/sessions/{setup.session.id}/graders", data={"email": setup.mai.email})
    ai.requests.clear()

    assert ask(setup, group).status_code == 403
    assert approve(setup, group) == 403
    assert ai.requests == []
    page = page_of(setup, group)
    assert "clear slides" not in page and "Your slides were clear" not in page


def test_only_instructors_ask_and_approve(setup: Setup, group: Group, ai: FakeAssistant) -> None:
    people = {"nobody": 401, "vy": 404, "ha": 404, "duc": 403}

    assert {who: ask(setup, group, who).status_code for who in people} == people
    assert ai.requests == []
    ask(setup, group)
    assert {who: approve(setup, group, who=who) for who in people} == people
    # Duc submitted a mark, so Duc sees the marks, but not the draft.
    assert "Your slides were clear" not in page_of(setup, group, "duc")


# --- What is sent (BR-13) ---


def test_only_criteria_and_submitted_comments_are_given_to_the_ai(
    setup: Setup, group: Group, criteria: list[Criterion], ai: FakeAssistant
) -> None:
    khoa = setup.world.person("Khoa")
    setup.world.mark(group, khoa, "1", draft=True, notes=("a private draft",))

    ask(setup, group)

    [(sent_criteria, notes)] = ai.requests
    assert [one.name for one in sent_criteria] == ["C1", "C2"]
    first, second = (one.id for one in criteria)
    assert notes == [
        Note("clear slides", first),
        Note("text too small", first),
        Note("proof unclear", second),
        Note("nice pace"),
    ]


# --- Answers that cannot be used, and changes while waiting ---


def test_the_answer_is_checked(setup: Setup, group: Group, ai: FakeAssistant) -> None:
    ai.answer = [
        Sentence("  Two \n words ", GOOD, uuid4(), (1, 1, 0)),
        Sentence(" ", GOOD, None, (0,)),
        *[Sentence("x" * 2_000, BETTER, None, (0,))] * 200,
    ]
    ask(setup, group)

    draft = waiting(setup, group)
    assert draft is not None
    assert draft.sentences[0] == Sentence("Two words", GOOD, None, (0, 1))
    assert len(draft.sentences) == 99
    assert len(draft.sentences[1].text) == 1_000


def test_an_empty_answer_is_not_a_draft(setup: Setup, group: Group, ai: FakeAssistant) -> None:
    ai.answer = []
    assert ask(setup, group).status_code == 503
    assert waiting(setup, group) is None


def test_text_from_the_ai_is_not_code(setup: Setup, group: Group, ai: FakeAssistant) -> None:
    ai.answer = [Sentence("<script>alert(1)</script>", GOOD, None, (0,))]
    ask(setup, group)
    assert "<script>alert" not in setup.as_("mai").get(f"/groups/{group.id}").text


def test_a_new_draft_replaces_the_waiting_one(setup: Setup, group: Group) -> None:
    ask(setup, group)
    old = waiting(setup, group)
    assert old is not None
    ask(setup, group)
    new = waiting(setup, group)
    assert new is not None and new.id != old.id

    late = setup.as_("mai").post(f"/groups/{group.id}/draft/{old.id}/approve", data={"text": "x"})

    assert late.status_code == 400
    assert final_comment(setup, group) is None
    assert approve(setup, group) == 303
    assert approve(setup, group) == 400


def test_an_approved_draft_is_kept_as_a_record(setup: Setup, group: Group) -> None:
    ask(setup, group)
    draft = waiting(setup, group)
    assert draft is not None
    approve(setup, group)
    approve_again = ask(setup, group)
    assert approve_again.status_code == 303
    assert approve(setup, group, "A better text") == 303

    assert final_comment(setup, group) == "A better text"
    with setup.world.uow() as uow:
        kept = uow._session.get(FeedbackDraft, draft.id)
        assert kept is not None and kept.state is DraftState.APPROVED


def test_graders_can_save_while_the_ai_is_writing(
    setup: Setup, group: Group, criteria: list[Criterion], ai: FakeAssistant
) -> None:
    fields = {f"points-{one.id}": "5" for one in criteria} | {"submit": "yes"}
    answers: list[int] = []
    ai.meanwhile = lambda: answers.append(
        setup.as_("duc").post(f"/groups/{group.id}/mark", data=fields).status_code
    )

    assert ask(setup, group).status_code == 303

    assert answers == [303]
    assert "notes have changed" in page_of(setup, group)


def test_no_database_connection_is_held_while_the_ai_is_writing(
    setup: Setup, group: Group, app: FastAPI, ai: FakeAssistant
) -> None:
    held: list[int] = []
    ai.meanwhile = lambda: held.append(app.state.engine.pool.checkedout())

    ask(setup, group)

    assert held == [0]


def test_finalised_while_the_ai_is_writing(setup: Setup, group: Group, ai: FakeAssistant) -> None:
    ai.meanwhile = lambda: finalise(setup, group, "Done already")

    assert ask(setup, group).status_code == 400

    assert waiting(setup, group) is None
    assert final_comment(setup, group) == "Done already"
    assert ask(setup, group).status_code == 400
    assert approve(setup, group) == 400


# --- The Gemini adapter, with a pretend connection ---


def gemini(answer: object, sent: list[urllib.request.Request] | None = None) -> GeminiAssistant:
    def send(request: urllib.request.Request) -> bytes:
        if sent is not None:
            sent.append(request)
        if isinstance(answer, Exception):
            raise answer
        return answer if isinstance(answer, bytes) else json.dumps(answer).encode()

    return GeminiAssistant("a-pretend-key", "some-model", send)


def completed(text: str) -> dict[str, object]:
    thought = {"type": "thought", "content": [{"type": "text", "text": "hm"}]}
    output = {"type": "model_output", "content": [{"type": "text", "text": text}]}
    return {"status": "completed", "steps": [thought, output]}


ONE = Criterion(uuid4(), "Slides", 5, 1)  # type: ignore[arg-type]
NOTES = [Note("clear slides", ONE.id), Note("nice pace")]
SENTENCES = [
    {"text": "Clear slides.", "kind": "strength", "criterion": 1, "notes": [1]},
    {"text": "Good pace.", "kind": "improvement", "criterion": 0, "notes": [2, 7]},
    {"text": "Hm.", "kind": "strength", "criterion": 5, "notes": [0]},
]


def test_gemini_request_and_answer() -> None:
    sent: list[urllib.request.Request] = []

    found = gemini(completed(json.dumps({"sentences": SENTENCES})), sent).draft_feedback(
        [ONE], NOTES
    )

    assert found == [
        Sentence("Clear slides.", GOOD, ONE.id, (0,)),
        Sentence("Good pace.", BETTER, None, (1, 6)),
        Sentence("Hm.", GOOD, None, (-1,)),
    ]
    [request] = sent
    assert request.full_url.startswith("https://generativelanguage.googleapis.com/")
    assert "a-pretend-key" not in request.full_url
    assert request.get_header("X-goog-api-key") == "a-pretend-key"
    assert isinstance(request.data, bytes)
    body = json.loads(request.data)
    assert body["store"] is False  # Google must not keep the request for later use
    assert body["model"] == "some-model"
    assert json.loads(body["input"]) == {
        "criteria": [{"number": 1, "name": "Slides"}],
        "notes": [
            {"number": 1, "criterion": 1, "text": "clear slides"},
            {"number": 2, "criterion": 0, "text": "nice pace"},
        ],
    }


@pytest.mark.parametrize(
    "answer",
    [
        TimeoutError("too slow"),
        OSError("no connection"),
        IncompleteRead(b"half an ans"),
        b"<html>an error page</html>",
        {"error": "quota"},
        {"status": "incomplete", "steps": []},
        {"status": "completed", "steps": None},
        completed("not JSON"),
        completed("[]"),
        completed('{"sentences": [{"text": "No kind"}]}'),
        completed('{"sentences": [{"text": "x", "kind": "mark", "criterion": 0, "notes": []}]}'),
    ],
)
def test_gemini_without_a_usable_answer(answer: object, caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.DEBUG), pytest.raises(AiUnavailableError):
        gemini(answer).draft_feedback([ONE], NOTES)
    assert "a-pretend-key" not in caplog.text and "clear slides" not in caplog.text


# --- Choosing a service ---


def test_the_service_depends_on_the_settings(
    database_url: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    for name in ("GEMINI_API_KEY", "VINGRADE_PRACTICE_AI"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("DATABASE_URL", database_url)
    kinds = []
    for name in ("", "VINGRADE_PRACTICE_AI", "GEMINI_API_KEY"):
        if name:
            monkeypatch.setenv(name, "1")
        settings = Settings.from_env()
        kinds.append(type(create_app(settings).state.assistant))
    assert kinds == [NoAssistant, PracticeAssistant, GeminiAssistant]
    assert "gemini_key" not in repr(settings)


def test_practice_drafts_are_marked(setup: Setup, group: Group, app: FastAPI) -> None:
    app.state.assistant = PracticeAssistant()
    ask(setup, group)
    draft = waiting(setup, group)
    assert draft is not None
    assert all(one.text.startswith("[Practice, no AI]") for one in draft.sentences)
    assert "[Practice, no AI] proof unclear" in page_of(setup, group)
