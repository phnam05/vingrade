"""AI feedback drafts: from graders' notes to an approved final comment (US-18, BR-12 to BR-14)."""

from collections.abc import Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from uuid import UUID

from vingrade.grading.access import SessionAccess, group_access, may_see_marks
from vingrade.grading.errors import AiUnavailableError, NotAllowedError, RuleError
from vingrade.grading.marking import GroupView, MarkSummary, score_of
from vingrade.grading.models import (
    Criterion,
    DraftState,
    FeedbackDraft,
    Mark,
    Note,
    Result,
    Sentence,
    SentenceKind,
    User,
)
from vingrade.grading.ports import Assistant, UnitOfWork
from vingrade.grading.results import clean_comment, instructor_access

MAX_SENTENCES, MAX_SENTENCE = 100, 1_000


def collect_notes(criteria: Sequence[Criterion], marks: Sequence[tuple[User, Mark]]) -> list[Note]:
    """All comments on the first criterion, then the second, and the overall comments last.

    Graders' names and points are left out here, so they cannot reach the AI service (BR-13).
    """
    notes = [
        Note(score.comment, criterion.id)
        for criterion in criteria
        for _, mark in marks
        if (score := score_of(mark, criterion.id)) and score.comment.strip()
    ]
    return notes + [Note(mark.overall_comment) for _, mark in marks if mark.overall_comment.strip()]


def check_sentences(
    sentences: Sequence[Sentence], criteria: Sequence[Criterion], note_count: int
) -> list[Sentence]:
    """Never trust the answer: keep only criteria and notes that exist (BR-14)."""
    known = {criterion.id for criterion in criteria}
    checked = [
        replace(
            one,
            text=" ".join(one.text.split())[:MAX_SENTENCE],
            criterion_id=one.criterion_id if one.criterion_id in known else None,
            sources=tuple(sorted({place for place in one.sources if 0 <= place < note_count})),
        )
        for one in sentences[:MAX_SENTENCES]
        if one.text.strip()
    ]
    if not checked:
        raise AiUnavailableError("The answer had no sentences.")
    return checked


def require_open(uow: UnitOfWork, access: SessionAccess, group_id: UUID) -> None:
    access.require_instructor()
    if not may_see_marks(access, uow.marks.own(group_id, access.user.id)):
        raise NotAllowedError("Submit your own mark for this group first.")
    if uow.results.is_finalised(group_id):
        raise RuleError("This group is finalised. Reopen it to change the feedback.")


def request_draft(
    uow: UnitOfWork, assistant: Assistant, user: User, group_id: UUID, now: datetime
) -> None:
    access, _ = group_access(uow, user, group_id)
    require_open(uow, access, group_id)
    criteria = uow.rubrics.criteria(access.session.id)
    notes = collect_notes(criteria, uow.marks.submitted(group_id))
    if not notes:
        raise RuleError("There are no notes to use: the submitted marks have no comments.")

    # The answer can take a while. Nobody has to wait for a lock or a connection meanwhile.
    uow.commit()
    answer = assistant.draft_feedback(criteria, notes)
    sentences = check_sentences(answer, criteria, len(notes))

    # Things may have changed since, so ask for permission again.
    access, _ = instructor_access(uow, user, group_id)
    require_open(uow, access, group_id)
    if old := uow.drafts.waiting(group_id):
        uow.drafts.delete(old)
    uow.drafts.add(FeedbackDraft(group_id, user.id, now, notes, sentences))
    uow.commit()


def approve_draft(uow: UnitOfWork, user: User, group_id: UUID, draft_id: UUID, text: str) -> None:
    """The text as the instructor edited it becomes the final comment."""
    access, _ = instructor_access(uow, user, group_id)
    require_open(uow, access, group_id)
    draft = uow.drafts.waiting(group_id)
    if draft is None or draft.id != draft_id:
        raise RuleError("This draft was approved or replaced. Look at the page again first.")
    comment = clean_comment(text)
    result = uow.results.result(group_id)
    if result is None:
        result = Result(group_id)
        uow.results.add(result)
    result.final_comment = comment
    draft.state = DraftState.APPROVED
    uow.commit()


@dataclass(frozen=True)
class DraftPart:
    """The sentences about one criterion, or the overall ones."""

    title: str
    strengths: list[Sentence]
    improvements: list[Sentence]


@dataclass(frozen=True)
class DraftView:
    draft: FeedbackDraft
    parts: list[DraftPart]
    notes_changed: bool

    @property
    def text(self) -> str:
        """The draft as one text, for the instructor to edit."""
        blocks = []
        for part in self.parts:
            lines = [part.title]
            if part.strengths:
                lines.append("Strengths: " + " ".join(one.text for one in part.strengths))
            if part.improvements:
                lines.append("To improve: " + " ".join(one.text for one in part.improvements))
            blocks.append("\n".join(lines))
        return "\n\n".join(blocks)


def split(title: str, sentences: Sequence[Sentence]) -> DraftPart:
    return DraftPart(
        title,
        [one for one in sentences if one.kind is SentenceKind.STRENGTH],
        [one for one in sentences if one.kind is SentenceKind.IMPROVEMENT],
    )


def view_draft(uow: UnitOfWork, view: GroupView, summary: MarkSummary) -> DraftView | None:
    """The caller passes the summary, which only people who may see the marks have (BR-1)."""
    draft = uow.drafts.waiting(view.group.id) if view.access.is_instructor else None
    if draft is None:
        return None
    places: list[tuple[UUID | None, str]] = [(one.id, one.name) for one in view.criteria]
    parts = [
        split(title, found)
        for place, title in [*places, (None, "Overall")]
        if (found := [one for one in draft.sentences if one.criterion_id == place])
    ]
    return DraftView(draft, parts, collect_notes(view.criteria, summary.marks) != draft.notes)
