from flashcards.exceptions import FlashcardNotFound, FlashcardValidationError
from flashcards.models import Flashcard
from flashcards.repository import FlashcardRepository


class FlashcardService:
    """Application service orchestrating flashcard operations."""

    def __init__(
        self,
        repository: FlashcardRepository,
        max_create_batch: int = 25,
        max_update_batch: int = 25,
    ):
        self.repository = repository
        self.max_create_batch = max_create_batch
        self.max_update_batch = max_update_batch

    def list_flashcards(self, empty_only: bool = False, page_title: str | None = None) -> list[Flashcard]:
        return self.repository.list_flashcards(empty_only=empty_only, page_title=page_title)

    def add_flashcard(self, frontside: str, backside: str | None = "", page_title: str | None = None) -> Flashcard:
        self._validate(frontside)
        flashcard = Flashcard(frontside=frontside.strip(), backside=backside or "")
        return self.repository.add_flashcard(flashcard, page_title=page_title)

    def add_flashcards_bulk(
        self, items: list[Flashcard], page_title: str | None = None
    ) -> list[Flashcard]:
        if len(items) > self.max_create_batch:
            raise FlashcardValidationError(f"Cannot create more than {self.max_create_batch} flashcards per request.")
        created: list[Flashcard] = []
        for item in items:
            self._validate(item.frontside)
        return self.repository.add_flashcards_bulk(items, page_title=page_title)

    def update_flashcard(
        self, block_id: str, frontside: str, backside: str | None = "", page_title: str | None = None
    ) -> Flashcard:
        self._validate(frontside)
        flashcard = Flashcard(block_id=block_id, frontside=frontside.strip(), backside=backside or "")
        updated = self.repository.update_flashcard(block_id, flashcard, page_title=page_title)
        if not updated:
            raise FlashcardNotFound(f"Flashcard with block id {block_id} not found")
        return updated

    def update_flashcards_bulk(
        self, updates: list[Flashcard], page_title: str | None = None
    ) -> list[Flashcard]:
        if len(updates) > self.max_update_batch:
            raise FlashcardValidationError(f"Cannot update more than {self.max_update_batch} flashcards per request.")
        updated_cards: list[Flashcard] = []
        for card in updates:
            if not card.block_id:
                raise FlashcardValidationError("block_id is required for bulk update items.")
            self._validate(card.frontside)
        return self.repository.update_flashcards_bulk(updates, page_title=page_title)

    @staticmethod
    def _validate(frontside: str) -> None:
        if not frontside or not frontside.strip():
            raise FlashcardValidationError("Flashcard frontside cannot be empty.")
