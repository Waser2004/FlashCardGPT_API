from flashcards.exceptions import FlashcardNotFound, FlashcardValidationError
from flashcards.models import Flashcard
from flashcards.repository import FlashcardRepository


class FlashcardService:
    """Application service orchestrating flashcard operations."""

    def __init__(self, repository: FlashcardRepository):
        self.repository = repository

    def list_flashcards(self, empty_only: bool = False, page_title: str | None = None) -> list[Flashcard]:
        return self.repository.list_flashcards(empty_only=empty_only, page_title=page_title)

    def add_flashcard(self, frontside: str, backside: str | None = "", page_title: str | None = None) -> Flashcard:
        self._validate(frontside)
        flashcard = Flashcard(frontside=frontside.strip(), backside=backside or "")
        return self.repository.add_flashcard(flashcard, page_title=page_title)

    def update_flashcard(
        self, block_id: str, frontside: str, backside: str | None = "", page_title: str | None = None
    ) -> Flashcard:
        self._validate(frontside)
        flashcard = Flashcard(block_id=block_id, frontside=frontside.strip(), backside=backside or "")
        updated = self.repository.update_flashcard(block_id, flashcard, page_title=page_title)
        if not updated:
            raise FlashcardNotFound(f"Flashcard with block id {block_id} not found")
        return updated

    @staticmethod
    def _validate(frontside: str) -> None:
        if not frontside or not frontside.strip():
            raise FlashcardValidationError("Flashcard frontside cannot be empty.")
