import argparse
import json
from pathlib import Path

from app.config import Settings
from flashcards.repository import NotionFlashcardRepository
from flashcards.service import FlashcardService
from notion_gateway.client import build_notion_client


def load_flashcards_from_file(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)

    if not isinstance(data, list):
        raise ValueError("Flashcard file must contain a list of objects with frontside/backside.")
    return data


def main() -> None:
    parser = argparse.ArgumentParser(description="Sync local flashcards JSON to Notion.")
    parser.add_argument("file", type=Path, help="Path to JSON file containing flashcards.")
    args = parser.parse_args()

    flashcards = load_flashcards_from_file(args.file)

    settings = Settings()
    client = build_notion_client(settings.notion_api_key)
    repository = NotionFlashcardRepository(
        client, page_id=settings.notion_page_id, page_title=settings.notion_page_title
    )
    service = FlashcardService(repository)

    for card in flashcards:
        frontside = card.get("frontside")
        backside = card.get("backside", "")
        service.add_flashcard(frontside=frontside, backside=backside)
        print(f"Synced: {frontside}")


if __name__ == "__main__":
    main()
