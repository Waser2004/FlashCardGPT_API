from fastapi.testclient import TestClient

from app.dependencies import get_flashcard_service
from app.main import create_app
from flashcards.service import FlashcardService


def setup_test_app(service: FlashcardService) -> TestClient:
    app = create_app()
    app.dependency_overrides[get_flashcard_service] = lambda: service
    return TestClient(app)


def test_list_flashcards_route(dummy_repository):
    client = setup_test_app(FlashcardService(dummy_repository))
    response = client.get("/flashcards", params={"page_title": "Any"})
    assert response.status_code == 200
    payload = response.json()
    assert len(payload) == 2
    assert payload[0]["frontside"]


def test_create_flashcard_route(dummy_repository):
    client = setup_test_app(FlashcardService(dummy_repository))
    response = client.post(
        "/flashcards",
        params={"page_title": "Any"},
        json={"flashcards": [{"frontside": "API added", "backside": "Back"}]},
    )
    assert response.status_code == 201
    body = response.json()
    assert isinstance(body, list)
    assert body[0]["frontside"] == "API added"


def test_update_flashcard_route(dummy_repository):
    client = setup_test_app(FlashcardService(dummy_repository))
    response = client.post(
        "/flashcards/block-1",
        params={"page_title": "Any"},
        json={"frontside": "Updated", "backside": "New"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["frontside"] == "Updated"
    assert body["backside"] == "New"


def test_bulk_update_flashcards_route(dummy_repository):
    client = setup_test_app(FlashcardService(dummy_repository))
    response = client.post(
        "/flashcards/bulk-update",
        params={"page_title": "Any"},
        json={
            "updates": [
                {"block_id": "block-1", "frontside": "Bulk Updated 1", "backside": "Back 1"},
                {"block_id": "block-2", "frontside": "Bulk Updated 2", "backside": "Back 2"},
            ]
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert len(payload) == 2
    assert payload[0]["frontside"] == "Bulk Updated 1"
