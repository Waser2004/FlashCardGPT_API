from __future__ import annotations

from flashcards.models import Flashcard


def extract_rich_text(rich_text_array: list[dict]) -> str:
    """Extract plain text from Notion rich_text array, keeping equations as $expr$."""
    text = ""
    for item in rich_text_array:
        if item.get("type") == "text":
            text += item.get("plain_text", "")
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


def build_paragraph_block(text: str) -> dict:
    """Create a Notion paragraph block with parsed rich text."""
    return {
        "object": "block",
        "type": "paragraph",
        "paragraph": {"rich_text": parse_text_with_equations(text)},
    }


def build_toggle_block(frontside: str, backside: str | None = "") -> dict:
    """Create a Notion toggle block for a flashcard."""
    toggle_block = {
        "object": "block",
        "type": "toggle",
        "toggle": {
            "rich_text": parse_text_with_equations(frontside),
            "color": "default",
        },
    }

    if backside:
        toggle_block["toggle"]["children"] = [build_paragraph_block(backside)]

    return toggle_block
