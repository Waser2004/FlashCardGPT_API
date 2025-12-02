from __future__ import annotations

import re

from flashcards.models import Flashcard


def extract_rich_text(rich_text_array: list[dict]) -> str:
    """Extract plain text from Notion rich_text array, keeping equations as $expr$."""
    text = ""
    for item in rich_text_array:
        if item.get("type") == "text":
            text += item.get("plain_text", "") or item.get("text", {}).get("content", "")
        elif item.get("type") == "equation":
            expression = item.get("equation", {}).get("expression", "")
            text += f"${expression}$"
    return text


def extract_block_text(block: dict) -> str:
    """Extract text from supported block types."""
    block_type = block.get("type")
    if block_type in {
        "paragraph",
        "heading_1",
        "heading_2",
        "heading_3",
        "bulleted_list_item",
        "numbered_list_item",
    }:
        return extract_rich_text(block.get(block_type, {}).get("rich_text", []))
    return ""


def extract_toggle_flashcards(blocks: list[dict]) -> list[Flashcard]:
    """Convert toggle blocks to flashcard domain objects."""
    flashcards: list[Flashcard] = []
    for block in blocks:
        if block.get("type") == "toggle":
            frontside = extract_rich_text(block.get("toggle", {}).get("rich_text", []))
            backside_parts: list[str] = []

            for child in block.get("children", []) or []:
                child_text = extract_block_text(child)
                if child_text:
                    backside_parts.append(child_text)

            flashcards.append(
                Flashcard(
                    frontside=frontside,
                    backside="\n".join(backside_parts),
                    block_id=block.get("id"),
                )
            )

        if block.get("has_children") and block.get("children"):
            flashcards.extend(extract_toggle_flashcards(block["children"]))

    return flashcards


def parse_text_with_equations(text: str) -> list[dict]:
    """Parse raw text and convert math equations to Notion rich_text format."""
    rich_text: list[dict] = []
    parts = text.split("$")

    for i, part in enumerate(parts):
        if part == "":
            continue
        if i % 2 == 0:
            rich_text.append({"type": "text", "text": {"content": part}})
        else:
            rich_text.append({"type": "equation", "equation": {"expression": part}})

    if not rich_text:
        rich_text.append({"type": "text", "text": {"content": text}})

    return rich_text


def markdown_to_rich_text(text: str) -> list[dict]:
    """Convert a limited subset of Markdown to Notion rich_text with annotations.

    Math ($...$) is parsed first, then Markdown is applied to non-math segments to avoid
    formatting breaking equations.
    """
    tokens: list[dict] = []

    math_parts = text.split("$")
    for i, part in enumerate(math_parts):
        if part == "":
            continue
        if i % 2 == 1:
            # Math segment
            tokens.append({"type": "equation", "equation": {"expression": part}})
        else:
            tokens.extend(_parse_markdown_segment(part))

    return tokens or [{"type": "text", "text": {"content": text}}]


def _parse_markdown_segment(segment: str) -> list[dict]:
    """Parse bold/italic/code in a non-math segment."""
    tokens: list[dict] = []
    pattern = re.compile(r"(`[^`]+`|\*\*[^*]+\*\*|\*[^*]+\*)")
    pos = 0

    def append_plain(segment: str):
        if segment:
            tokens.append({"type": "text", "text": {"content": segment}})

    for match in pattern.finditer(segment):
        if match.start() > pos:
            append_plain(segment[pos : match.start()])
        token = match.group(0)
        if token.startswith("`"):
            tokens.append(
                {
                    "type": "text",
                    "text": {"content": token[1:-1]},
                    "annotations": {"code": True},
                }
            )
        elif token.startswith("**"):
            tokens.append(
                {
                    "type": "text",
                    "text": {"content": token[2:-2]},
                    "annotations": {"bold": True},
                }
            )
        elif token.startswith("*"):
            tokens.append(
                {
                    "type": "text",
                    "text": {"content": token[1:-1]},
                    "annotations": {"italic": True},
                }
            )
        pos = match.end()

    if pos < len(segment):
        append_plain(segment[pos:])

    return tokens or [{"type": "text", "text": {"content": segment}}]


def build_paragraph_block(text: str) -> dict:
    """Create a Notion paragraph block with parsed rich text."""
    return {
        "object": "block",
        "type": "paragraph",
        "paragraph": {"rich_text": markdown_to_rich_text(text)},
    }


def build_toggle_block(frontside: str, backside: str | None = "") -> dict:
    """Create a Notion toggle block for a flashcard."""
    toggle_block = {
        "object": "block",
        "type": "toggle",
        "toggle": {
            "rich_text": markdown_to_rich_text(frontside),
            "color": "default",
        },
    }

    if backside:
        toggle_block["toggle"]["children"] = [build_paragraph_block(backside)]

    return toggle_block
