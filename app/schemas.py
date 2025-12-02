from pydantic import BaseModel, Field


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
