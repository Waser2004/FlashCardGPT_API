# FlashcardGPT API

This repositry provides an API for a custom GPT on Chatgpt

### Project
The project creates a API (using the fastAPI library) with the following three endpoints

- `GET` flashcards/get(empty)
    This should return a list of all toogle lists / the toogles that have only a frontside (if empty set to true)
    The desired return-format: [{"frontside": "...", "backside": "..."}] *May need to include Notion specific data about the block for later updating*

- `POST` flashcard/update(block, frontside, backside)
    This endpoint is used to update a already existing toggle list

- `POST` flashcard/add(frontside, backside)
    This endpoint is used to add a new flashcard

## Implementation Plan

### Base layout

- Keep `README.md`, `pyproject.toml`, `.env.example`, `.gitignore` in the repo root and keep `.venv/` excluded from version control.
- Use dedicated packages for the API surface (`app/`), flashcard domain logic (`flashcards/`), Notion-specific infrastructure (`notion_gateway/`), automated tests (`tests/`), and helper scripts (`scripts/`).
- Target folder tree:

```text
flashcardgpt_api/
  app/
    __init__.py
    main.py
    config.py
    dependencies.py
    api/
      __init__.py
      routers/
        __init__.py
        flashcards.py
    schemas.py
  flashcards/
    __init__.py
    models.py
    repository.py
    service.py
  notion_gateway/
    __init__.py
    client.py
    mappers.py
    dto.py
  tests/
    conftest.py
    test_flashcards_service.py
    test_flashcards_router.py
    fixtures/
      sample_toggle_blocks.json
  scripts/
    dump_flashcards.py
    sync_flashcards.py
```

### Configuration and wiring

- `app/config.py`: Pydantic `Settings` loading `NOTION_API_KEY`, default page IDs, and other tunables (dotenv locally).
- `app/dependencies.py`: dependency providers for settings, Notion client, and flashcard service instances.
- `app/main.py`: FastAPI app factory, health check endpoint, router inclusion.
- `app/api/routers/flashcards.py`: implement `GET /flashcards`, `POST /flashcards` (create), and `POST /flashcards/{block_id}` (update existing block) leveraging schemas from `app/schemas.py`.

### Domain layer (`flashcards/`)

- `models.py`: dataclasses or Pydantic models representing flashcards and optional Notion metadata.
- `repository.py`: repository interface describing `list_flashcards(empty_only=False)`, `add_flashcard`, and `update_flashcard`.
- `service.py`: `FlashcardService` orchestrating repositories, validation, and error translation between API and Notion gateway.

### Notion integration (`notion_gateway/`)

- `client.py`: wrapper around `notion_client.Client` for search, list, append, and update operations (handles pagination).
- `dto.py`: typed helpers that match the subset of Notion payloads used (toggle blocks, rich text).
- `mappers.py`: conversions between Notion DTOs and domain models, including helpers like `extract_toggle_flashcards` and `parse_text_with_equations`. Implement `NotionFlashcardRepository` here or in the domain layer but backed by these mappers.

### Error handling

- Define custom exceptions (e.g., `FlashcardNotFound`, `NotionGatewayError`) under `flashcards/exceptions.py`.
- Register FastAPI exception handlers in `app/main.py` to translate domain errors to HTTP responses.

### Testing strategy

- `tests/fixtures/sample_toggle_blocks.json`: trimmed Notion responses to keep parsing tests deterministic.
- `tests/test_flashcards_service.py`: unit tests for service logic such as empty-only filtering and validation rules.
- `tests/test_flashcards_router.py`: FastAPI `TestClient` exercising endpoints with dependency overrides/mocked repositories.
- Optional `tests/test_notion_repository.py` using VCR.py or stub client to ensure Notion mappings behave.

### Developer experience

- `scripts/dump_flashcards.py`: CLI helper to print current flashcards via the service layer.
- `scripts/sync_flashcards.py`: bulk sync tool to push local JSON/YAML flashcards to Notion.
- Expand `README.md` with setup instructions, environment variables, run commands, and API usage examples once implementation matures.

## Running the API

1. Copy `.env.example` to `secrets.env` and fill in `NOTION_API_KEY` plus either `NOTION_PAGE_ID` or `NOTION_PAGE_TITLE`.
2. Install dependencies: `pip install -e .[dev]` (or `pip install -e .` for runtime only).
3. Start the server: `uvicorn app.main:app --reload`.
4. Available endpoints:
   - `GET /flashcards?empty_only=true|false&page_title=Your+Page`
   - `POST /flashcards?page_title=Your+Page` with `{ "frontside": "...", "backside": "..." }`
   - `POST /flashcards/{block_id}?page_title=Your+Page` to update an existing toggle
