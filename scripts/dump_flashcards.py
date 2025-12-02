from app.config import Settings
from flashcards.repository import NotionFlashcardRepository
from flashcards.service import FlashcardService
from notion_gateway.client import build_notion_client


def main() -> None:
    settings = Settings()
    client = build_notion_client(settings.notion_api_key)
    repository = NotionFlashcardRepository(
        client, page_id=settings.notion_page_id, page_title=settings.notion_page_title
    )
    service = FlashcardService(repository)

    page_title = settings.notion_page_title or None

    for card in service.list_flashcards(page_title=page_title):
        backside = card.backside or "<empty>"
        print(f"- {card.frontside} -> {backside} ({card.block_id})")


if __name__ == "__main__":
    main()
