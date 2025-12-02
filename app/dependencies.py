from functools import lru_cache
from fastapi import Depends

from app.config import Settings
from flashcards.repository import NotionFlashcardRepository
from flashcards.service import FlashcardService
from notion_gateway.client import NotionClientWrapper, build_notion_client


@lru_cache
def get_settings() -> Settings:
    return Settings()


def get_notion_client(settings: Settings = Depends(get_settings)) -> NotionClientWrapper:
    return build_notion_client(settings.notion_api_key)


def get_flashcard_service(
    notion_client: NotionClientWrapper = Depends(get_notion_client),
    settings: Settings = Depends(get_settings),
) -> FlashcardService:
    repository = NotionFlashcardRepository(
        notion_client,
        page_id=settings.notion_page_id,
        page_title=settings.notion_page_title,
    )
    return FlashcardService(
        repository,
        max_create_batch=settings.max_bulk_create,
        max_update_batch=settings.max_bulk_update,
    )
