from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional

from notion_client.errors import APIResponseError

from flashcards.exceptions import FlashcardNotFound, NotionGatewayError
from flashcards.models import Flashcard
from notion_gateway import mappers
from notion_gateway.client import NotionClientWrapper


class FlashcardRepository(ABC):
    @abstractmethod
    def list_flashcards(self, empty_only: bool = False, page_title: str | None = None) -> list[Flashcard]:
        raise NotImplementedError

    @abstractmethod
    def add_flashcard(self, flashcard: Flashcard, page_title: str | None = None) -> Flashcard:
        raise NotImplementedError

    @abstractmethod
    def update_flashcard(
        self, block_id: str, flashcard: Flashcard, page_title: str | None = None
    ) -> Optional[Flashcard]:
        raise NotImplementedError

    @abstractmethod
    def add_flashcards_bulk(self, flashcards: list[Flashcard], page_title: str | None = None) -> list[Flashcard]:
        raise NotImplementedError

    @abstractmethod
    def update_flashcards_bulk(
        self, flashcards: list[Flashcard], page_title: str | None = None
    ) -> list[Flashcard]:
        raise NotImplementedError


class NotionFlashcardRepository(FlashcardRepository):
    """Repository backed by Notion toggle blocks."""

    def __init__(
        self,
        notion_client: NotionClientWrapper,
        page_id: str | None = None,
        page_title: str | None = None,
    ):
        self.notion = notion_client
        self.page_id = page_id
        self.page_title = page_title

    def _resolve_page_id(self, page_title: str | None = None) -> str:
        try:
            if self.page_id and not page_title:
                return self.page_id

            title_to_use = page_title or self.page_title
            if not (self.page_id or title_to_use):
                raise NotionGatewayError("NOTION_PAGE_ID or NOTION_PAGE_TITLE must be configured.")

            if self.page_id and not page_title:
                return self.page_id

            page_id = self.notion.get_pageid_from_title(title_to_use)
            if not page_id:
                raise NotionGatewayError(f"Could not find Notion page with title '{title_to_use}'.")

            self.page_id = page_id
            return page_id
        except APIResponseError as exc:
            raise NotionGatewayError(f"Failed to resolve page: {exc}") from exc

    def list_flashcards(self, empty_only: bool = False, page_title: str | None = None) -> list[Flashcard]:
        page_id = self._resolve_page_id(page_title)
        try:
            blocks = self.notion.get_page_content(page_id)
            flashcards = mappers.extract_toggle_flashcards(blocks)
            if empty_only:
                flashcards = [card for card in flashcards if not card.backside]
            return flashcards
        except APIResponseError as exc:
            raise NotionGatewayError(f"Failed to fetch flashcards: {exc}") from exc

    def add_flashcard(self, flashcard: Flashcard, page_title: str | None = None) -> Flashcard:
        page_id = self._resolve_page_id(page_title)
        toggle_block = mappers.build_toggle_block(flashcard.frontside, flashcard.backside)
        try:
            result = self.notion.append_children(page_id, [toggle_block])
        except APIResponseError as exc:
            raise NotionGatewayError(f"Failed to add flashcard: {exc}") from exc

        created_block = None
        if isinstance(result, dict):
            created_block = (result.get("results") or [None])[0]

        return Flashcard(
            block_id=created_block.get("id") if created_block else None,
            frontside=flashcard.frontside,
            backside=flashcard.backside,
        )

    def add_flashcards_bulk(self, flashcards: list[Flashcard], page_title: str | None = None) -> list[Flashcard]:
        page_id = self._resolve_page_id(page_title)
        created: list[Flashcard] = []
        blocks = [mappers.build_toggle_block(card.frontside, card.backside) for card in flashcards]

        # Append in chunks to reduce requests and avoid timeouts
        chunk_size = 10
        for i in range(0, len(blocks), chunk_size):
            chunk = blocks[i : i + chunk_size]
            try:
                result = self.notion.append_children(page_id, chunk)
            except APIResponseError as exc:
                raise NotionGatewayError(f"Failed to add flashcards: {exc}") from exc

            results = result.get("results") if isinstance(result, dict) else None
            for idx, block in enumerate(chunk):
                created_block = results[idx] if results and idx < len(results) else None
                created.append(
                    Flashcard(
                        block_id=created_block.get("id") if created_block else None,
                        frontside=flashcards[i + idx].frontside,
                        backside=flashcards[i + idx].backside,
                    )
                )

        return created

    def update_flashcard(
        self, block_id: str, flashcard: Flashcard, page_title: str | None = None
    ) -> Optional[Flashcard]:
        """Update an existing toggle block and its first child paragraph."""
        try:
            self._update_toggle_frontside(block_id, flashcard.frontside)
            self._update_backside_child(block_id, flashcard.backside or "")
        except APIResponseError as exc:
            # surface not found separately
            if getattr(exc, "status", None) == 404:
                raise FlashcardNotFound(f"Flashcard with block id {block_id} not found") from exc
            raise NotionGatewayError(f"Failed to update flashcard: {exc}") from exc

        return Flashcard(block_id=block_id, frontside=flashcard.frontside, backside=flashcard.backside)

    def _update_toggle_frontside(self, block_id: str, text: str) -> None:
        rich_text = mappers.markdown_to_rich_text(text)
        self.notion.update_block_rich_text(block_id, "toggle", rich_text)

    def _update_backside_child(self, block_id: str, backside: str) -> None:
        """Ensure a single paragraph child exists for backside content."""
        existing_children = self.notion.get_block_children(block_id)

        if backside:
            rich_text = mappers.markdown_to_rich_text(backside)
            if existing_children:
                first_child = existing_children[0]
                self.notion.update_block_rich_text(first_child["id"], "paragraph", rich_text)
                # Remove any extra children to keep a single backside block
                for child in existing_children[1:]:
                    self.notion.delete_block(child["id"])
            else:
                paragraph = mappers.build_paragraph_block(backside)
                self.notion.append_children(block_id, [paragraph])
        else:
            # Remove children for empty backside
            for child in existing_children:
                self.notion.delete_block(child["id"])

    def update_flashcards_bulk(
        self, flashcards: list[Flashcard], page_title: str | None = None
    ) -> list[Flashcard]:
        updated: list[Flashcard] = []
        for card in flashcards:
            updated_card = self.update_flashcard(
                block_id=card.block_id or "",
                flashcard=card,
                page_title=page_title,
            )
            if updated_card:
                updated.append(updated_card)
        return updated
