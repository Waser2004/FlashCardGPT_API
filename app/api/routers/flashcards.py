from typing import List

from fastapi import APIRouter, Body, Depends, Query, status

from app import schemas
from app.dependencies import get_flashcard_service
from flashcards.service import FlashcardService
from flashcards.models import Flashcard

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
    response_model=List[schemas.FlashcardResponse],
    status_code=status.HTTP_201_CREATED,
)
async def create_flashcard(
    payload: schemas.FlashcardCreatePayload = Body(...),
    page_title: str | None = Query(None, description="Optional Notion page name override"),
    service: FlashcardService = Depends(get_flashcard_service),
) -> List[schemas.FlashcardResponse]:
    items = payload.to_list()
    domain_items = [
        Flashcard(frontside=item.frontside, backside=item.backside or "") for item in items
    ]
    cards = service.add_flashcards_bulk(domain_items, page_title=page_title)
    return [schemas.FlashcardResponse.model_validate(card.model_dump()) for card in cards]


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


@router.post(
    "/bulk-update",
    response_model=List[schemas.FlashcardResponse],
    status_code=status.HTTP_200_OK,
)
async def update_flashcards_bulk(
    payload: schemas.FlashcardUpdateBatchPayload,
    page_title: str | None = Query(None, description="Optional Notion page name override"),
    service: FlashcardService = Depends(get_flashcard_service),
) -> List[schemas.FlashcardResponse]:
    validated = payload.updates
    domain_updates = [
        Flashcard(block_id=item.block_id, frontside=item.frontside, backside=item.backside or "") for item in validated
    ]
    updated = service.update_flashcards_bulk(domain_updates, page_title=page_title)
    return [schemas.FlashcardResponse.model_validate(card.model_dump()) for card in updated]
