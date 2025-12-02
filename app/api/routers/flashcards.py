from typing import List

from fastapi import APIRouter, Depends, Query, status

from app import schemas
from app.dependencies import get_flashcard_service
from flashcards.service import FlashcardService

router = APIRouter()


@router.get(
    "",
    response_model=List[schemas.FlashcardResponse],
    status_code=status.HTTP_200_OK,
)
async def list_flashcards(
    empty_only: bool = Query(False, description="Return only toggles without backsides"),
    page_title: str | None = Query(None, description="Optional Notion page name override"),
    service: FlashcardService = Depends(get_flashcard_service),
) -> List[schemas.FlashcardResponse]:
    cards = service.list_flashcards(empty_only=empty_only, page_title=page_title)
    return [schemas.FlashcardResponse.model_validate(card.model_dump()) for card in cards]


@router.post(
    "",
    response_model=schemas.FlashcardResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_flashcard(
    payload: schemas.FlashcardCreate,
    page_title: str | None = Query(None, description="Optional Notion page name override"),
    service: FlashcardService = Depends(get_flashcard_service),
) -> schemas.FlashcardResponse:
    card = service.add_flashcard(
        frontside=payload.frontside, backside=payload.backside or "", page_title=page_title
    )
    return schemas.FlashcardResponse.model_validate(card.model_dump())


@router.post(
    "/{block_id}",
    response_model=schemas.FlashcardResponse,
    status_code=status.HTTP_200_OK,
)
async def update_flashcard(
    block_id: str,
    payload: schemas.FlashcardUpdate,
    page_title: str | None = Query(None, description="Optional Notion page name override"),
    service: FlashcardService = Depends(get_flashcard_service),
) -> schemas.FlashcardResponse:
    card = service.update_flashcard(
        block_id=block_id,
        frontside=payload.frontside,
        backside=payload.backside or "",
        page_title=page_title,
    )
    return schemas.FlashcardResponse.model_validate(card.model_dump())
