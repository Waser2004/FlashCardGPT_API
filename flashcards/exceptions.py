class FlashcardError(Exception):
    """Base error for flashcard operations."""


class FlashcardNotFound(FlashcardError):
    """Raised when a flashcard toggle block cannot be located."""


class FlashcardValidationError(FlashcardError):
    """Raised when a flashcard payload is invalid."""


class NotionGatewayError(FlashcardError):
    """Raised when Notion API communication fails."""
