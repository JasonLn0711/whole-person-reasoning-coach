class DomainError(ValueError):
    """Base class for deterministic domain rejections."""


class InvalidStateTransition(DomainError):
    """Raised when a state machine transition is not in its accepted graph."""
