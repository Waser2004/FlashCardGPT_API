import pytest

from flashcards.exceptions import FlashcardValidationError
from flashcards.models import Flashcard
from flashcards.service import FlashcardService


def test_list_flashcards_can_filter_empty(flashcard_service: FlashcardService):
    empty_only = flashcard_service.list_flashcards(empty_only=True)
    assert len(empty_only) == 1
    assert empty_only[0].frontside == "Front 2"
    assert empty_only[0].backside == ""


def test_add_flashcard_appends(flashcard_service: FlashcardService):
    created = flashcard_service.add_flashcard(frontside="New card", backside="Answer")
    assert isinstance(created, Flashcard)
    assert created.frontside == "New card"
    assert any(card.frontside == "New card" for card in flashcard_service.list_flashcards())


def test_update_flashcard_mutates_existing(flashcard_service: FlashcardService):
    updated = flashcard_service.update_flashcard(block_id="block-1", frontside="Updated", backside="Back updated")
    assert updated.frontside == "Updated"
    assert updated.backside == "Back updated"


def test_add_flashcard_requires_frontside(flashcard_service: FlashcardService):
    with pytest.raises(FlashcardValidationError):
        flashcard_service.add_flashcard(frontside="   ", backside="Nope")
