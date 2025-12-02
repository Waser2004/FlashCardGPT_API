from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.api.routers import flashcards as flashcards_router
from flashcards import exceptions


def create_app() -> FastAPI:
    app = FastAPI(title="FlashcardGPT API", version="0.0.5")

    register_exception_handlers(app)

    @app.get("/health", tags=["health"])
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(flashcards_router.router, prefix="/flashcards", tags=["flashcards"])

    return app


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(exceptions.FlashcardNotFound)
    async def handle_not_found(_, exc: exceptions.FlashcardNotFound) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": str(exc) or "Flashcard not found"})

    @app.exception_handler(exceptions.FlashcardValidationError)
    async def handle_validation(_, exc: exceptions.FlashcardValidationError) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(exceptions.NotionGatewayError)
    async def handle_gateway(_, exc: exceptions.NotionGatewayError) -> JSONResponse:
        return JSONResponse(status_code=502, content={"detail": str(exc)})


app = create_app()
