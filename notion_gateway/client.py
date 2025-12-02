from __future__ import annotations

from typing import Any

from notion_client import Client


class NotionClientWrapper:
    """Thin wrapper around the official Notion client with pagination helpers."""

    def __init__(self, api_key: str):
        self.client = Client(auth=api_key)

    def get_pageid_from_title(self, title: str) -> str | None:
        results = self.client.search(query=title)
        for item in results.get("results", []):
            if item.get("object") == "page":
                return item.get("id")
        return None

    def get_block_children(self, block_id: str) -> list[dict[str, Any]]:
        results: list[dict[str, Any]] = []
        response = self.client.blocks.children.list(block_id=block_id)
        results.extend(response.get("results", []))

        while response.get("has_more"):
            response = self.client.blocks.children.list(
                block_id=block_id, start_cursor=response["next_cursor"]
            )
            results.extend(response.get("results", []))

        return results

    def get_page_content(self, block_id: str) -> list[dict[str, Any]]:
        blocks = self.get_block_children(block_id)
        for block in blocks:
            if block.get("has_children"):
                block["children"] = self.get_page_content(block["id"])
        return blocks

    def append_children(self, block_id: str, children: list[dict]) -> dict:
        return self.client.blocks.children.append(block_id=block_id, children=children)

    def update_block_rich_text(self, block_id: str, block_type: str, rich_text: list[dict]) -> dict:
        return self.client.blocks.update(block_id=block_id, **{block_type: {"rich_text": rich_text}})

    def delete_block(self, block_id: str) -> dict:
        return self.client.blocks.delete(block_id=block_id)


def build_notion_client(api_key: str) -> NotionClientWrapper:
    return NotionClientWrapper(api_key=api_key)
