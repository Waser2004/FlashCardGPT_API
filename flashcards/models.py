from pydantic import BaseModel, Field


class Flashcard(BaseModel):
    """Domain model for a flashcard backed by a Notion toggle block."""

    frontside: str = Field(..., description="Visible side of the toggle block")
    backside: str | None = Field("", description="Hidden content inside the toggle")
    block_id: str | None = Field(
        None, description="Notion block identifier for updates"
    )

    class Config:
        allow_mutation = True
        frozen = False
