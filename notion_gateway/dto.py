from typing import Any, Dict, TypedDict


class FlashcardPayload(TypedDict, total=False):
    frontside: str
    backside: str
    block_id: str


class RichText(TypedDict, total=False):
    type: str
    text: Dict[str, Any]
    equation: Dict[str, str]
    plain_text: str
