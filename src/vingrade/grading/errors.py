"""Reasons why a request cannot be carried out. The web layer turns them into pages."""


class GradingError(Exception):
    """Base class, so the web layer can handle all of them in one place."""


class NotFoundError(GradingError):
    """The thing does not exist, or this person may not know that it exists."""


class NotAllowedError(GradingError):
    """The person can see the course, but their role does not allow this action."""


class AiUnavailableError(GradingError):
    """The AI service gave no usable answer. Everything else must keep working."""


class RuleError(GradingError):
    """The request breaks a rule. Each problem is a sentence the person can act on."""

    def __init__(self, *problems: str) -> None:
        super().__init__(" ".join(problems))
        self.problems = list(problems)
