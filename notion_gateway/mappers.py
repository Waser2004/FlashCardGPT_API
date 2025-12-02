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
    """Convert Markdown subset to Notion rich text with correct math + formatting order.

    - Math ($...$) is preserved as equation blocks.
    - Bold/italic can span across math; equations themselves cannot be bolded, but surrounding text keeps styling.
    - Inline code uses backticks and ignores bold/italic.
    """
    tokens: list[dict] = []

    bold = False
    italic = False
    code = False
    in_math = False

    buffer: list[str] = []
    code_buffer: list[str] = []
    math_buffer: list[str] = []

    def flush_text():
        if buffer:
            token = {"type": "text", "text": {"content": "".join(buffer)}}
            if bold or italic:
                token["annotations"] = {"bold": bold, "italic": italic}
            tokens.append(token)
            buffer.clear()

    def flush_code():
        if code_buffer:
            tokens.append(
                {"type": "text", "text": {"content": "".join(code_buffer)}, "annotations": {"code": True}}
            )
            code_buffer.clear()

    def flush_math():
        if math_buffer:
            tokens.append({"type": "equation", "equation": {"expression": "".join(math_buffer)}})
            math_buffer.clear()

    i = 0
    while i < len(text):
        ch = text[i]

        # Bold toggle (**)
        if not code and not in_math and text.startswith("**", i):
            flush_text()
            bold = not bold
            i += 2
            continue

        # Italic toggle (*)
        if not code and not in_math and ch == "*":
            flush_text()
            italic = not italic
            i += 1
            continue

        # Inline code
        if not in_math and ch == "`":
            if code:
                flush_code()
                code = False
            else:
                flush_text()
                code = True
            i += 1
            continue

        # Math
        if not code and ch == "$":
            if in_math:
                flush_math()
                in_math = False
            else:
                flush_text()
                in_math = True
            i += 1
            continue

        # Regular characters
        if in_math:
            math_buffer.append(ch)
        elif code:
            code_buffer.append(ch)
        else:
            buffer.append(ch)
        i += 1

    # Flush remaining buffers
    flush_text()
    flush_code()
    flush_math()

    # Clean empty annotations
    cleaned: list[dict] = []
    for token in tokens:
        if token.get("annotations") == {}:
            token.pop("annotations", None)
        cleaned.append(token)

    return cleaned or [{"type": "text", "text": {"content": text}}]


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
