"""What the app uses when there is no key for the Gemini API."""

from collections.abc import Sequence

from vingrade.grading.errors import AiUnavailableError
from vingrade.grading.models import Criterion, Note, Sentence, SentenceKind


class NoAssistant:
    """The app works without AI. Asking for a draft gives a message."""

    def draft_feedback(
        self, criteria: Sequence[Criterion], notes: Sequence[Note]
    ) -> list[Sentence]:
        raise AiUnavailableError("No key for the AI service is set.")


class PracticeAssistant:
    """Repeats the notes instead of asking an AI. For trying the pages: nothing is sent anywhere."""

    def draft_feedback(
        self, criteria: Sequence[Criterion], notes: Sequence[Note]
    ) -> list[Sentence]:
        kinds = (SentenceKind.STRENGTH, SentenceKind.IMPROVEMENT)
        sentences = [
            Sentence(
                f"[Practice, no AI] {note.text}", kinds[place % 2], note.criterion_id, (place,)
            )
            for place, note in enumerate(notes)
        ]
        return [*sentences, Sentence("[Practice, no AI] A sentence without a source.", kinds[1])]
