from pydantic import BaseModel, Field, model_validator


class FlashcardBase(BaseModel):
    frontside: str = Field(..., description="Front text of the flashcard toggle")
    backside: str | None = Field("", description="Optional backside content")


class FlashcardCreate(FlashcardBase):
    pass


class FlashcardUpdate(FlashcardBase):
    pass


class FlashcardResponse(FlashcardBase):
    block_id: str | None = Field(None, description="Notion block identifier")


class FlashcardUpdateWithId(FlashcardUpdate):
    block_id: str = Field(..., description="Notion block identifier to update")


class FlashcardCreatePayload(BaseModel):
    flashcard: FlashcardCreate | None = None
    flashcards: list[FlashcardCreate] | None = None

    @model_validator(mode="after")
    def ensure_payload(self):
        if not (self.flashcard or self.flashcards):
            raise ValueError("Provide either 'flashcard' or 'flashcards'.")
        return self

    def to_list(self) -> list[FlashcardCreate]:
        items: list[FlashcardCreate] = []
        if self.flashcard:
            items.append(self.flashcard)
        if self.flashcards:
            items.extend(self.flashcards)
        return items


class FlashcardUpdateBatchPayload(BaseModel):
    updates: list[FlashcardUpdateWithId]
