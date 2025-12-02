import pytest

from flashcards.models import Flashcard
from flashcards.repository import FlashcardRepository
from flashcards.service import FlashcardService


class DummyRepository(FlashcardRepository):
    def __init__(self):
        self.cards = [
            Flashcard(block_id="block-1", frontside="Front 1", backside="Back 1"),
            Flashcard(block_id="block-2", frontside="Front 2", backside=""),
        ]

    def list_flashcards(self, empty_only: bool = False, page_title: str | None = None) -> list[Flashcard]:
        if empty_only:
            return [card for card in self.cards if not card.backside]
        return list(self.cards)

    def add_flashcard(self, flashcard: Flashcard, page_title: str | None = None) -> Flashcard:
        new_card = Flashcard(
            block_id=f"block-{len(self.cards)+1}",
            frontside=flashcard.frontside,
            backside=flashcard.backside,
        )
        self.cards.append(new_card)
        return new_card

    def update_flashcard(self, block_id: str, flashcard: Flashcard, page_title: str | None = None) -> Flashcard | None:
        for idx, existing in enumerate(self.cards):
            if existing.block_id == block_id:
                updated = Flashcard(block_id=block_id, frontside=flashcard.frontside, backside=flashcard.backside)
                self.cards[idx] = updated
                return updated
        return None


@pytest.fixture()
def dummy_repository() -> DummyRepository:
    return DummyRepository()


@pytest.fixture()
def flashcard_service(dummy_repository: DummyRepository) -> FlashcardService:
    return FlashcardService(dummy_repository)
