"""What the app uses when there is no key for the Gemini API."""

from collections.abc import Sequence

from vingrade.grading.errors import AiUnavailableError
from vingrade.grading.models import (
    CodedGroup,
    Criterion,
    CriterionInput,
    Finding,
    LevelInput,
    Note,
    Sentence,
    SentenceKind,
)

NO_KEY = "No key for the AI service is set."
MARK = "[Practice, no AI]"
STRENGTH, IMPROVEMENT = SentenceKind.STRENGTH, SentenceKind.IMPROVEMENT


class NoAssistant:
    """The app works without AI. Asking for a draft gives a message."""

    def draft_feedback(
        self, criteria: Sequence[Criterion], notes: Sequence[Note]
    ) -> list[Sentence]:
        raise AiUnavailableError(NO_KEY)

    def summarise_class(self, groups: Sequence[CodedGroup]) -> list[Finding]:
        raise AiUnavailableError(NO_KEY)

    def suggest_rubric(self, brief: str) -> list[CriterionInput]:
        raise AiUnavailableError(NO_KEY)


class PracticeAssistant:
    """Repeats the notes instead of asking an AI. For trying the pages: nothing is sent anywhere."""

    def draft_feedback(
        self, criteria: Sequence[Criterion], notes: Sequence[Note]
    ) -> list[Sentence]:
        kinds = (STRENGTH, IMPROVEMENT)
        sentences = [
            Sentence(f"{MARK} {note.text}", kinds[place % 2], note.criterion_id, (place,))
            for place, note in enumerate(notes)
        ]
        return [*sentences, Sentence(f"{MARK} A sentence without a source.", kinds[1])]

    def summarise_class(self, groups: Sequence[CodedGroup]) -> list[Finding]:
        codes = [one.code for one in groups]
        return [
            Finding(f"{MARK} A strength that some groups share.", STRENGTH, tuple(codes[::2])),
            Finding(f"{MARK} A weakness that other groups share.", IMPROVEMENT, tuple(codes[1::2])),
        ]

    def suggest_rubric(self, brief: str) -> list[CriterionInput]:
        levels = [
            LevelInput("0", f"{MARK} Missing"),
            LevelInput("2.5", f"{MARK} Partly there"),
            LevelInput("5", f"{MARK} Complete"),
        ]
        return [CriterionInput(f"{MARK} {name}", "5", levels) for name in ("Content", "Delivery")]
