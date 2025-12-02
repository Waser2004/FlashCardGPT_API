# FlashcardGPT API

A FastAPI-based REST API that manages flashcards stored as Notion toggle blocks. This API is designed to work with a custom GPT on ChatGPT, enabling AI-powered flashcard creation and management directly from Notion.

## Features

- **List Flashcards**: Retrieve all flashcards from a Notion page
- **Create Flashcards**: Add new toggle blocks to Notion as flashcards
- **Update Flashcards**: Modify existing flashcard content
- **Filter Options**: Get only empty flashcards (toggles without backsides)
- **Flexible Page Selection**: Target specific Notion pages by ID or title

## Project Structure

```
FlashcardGPT_api/
├── app/                    # Main FastAPI application
│   ├── main.py            # App initialization and exception handlers
│   ├── config.py          # Environment configuration
│   ├── dependencies.py    # Dependency injection
│   ├── schemas.py         # Pydantic models for API
│   └── api/routers/       # API endpoints
│       └── flashcards.py  # Flashcard routes
├── flashcards/            # Core business logic
│   ├── models.py          # Flashcard domain models
│   ├── service.py         # Business logic layer
│   ├── repository.py      # Data access layer
│   └── exceptions.py      # Custom exceptions
├── notion_gateway/        # Notion API integration
│   ├── client.py          # Notion client wrapper
│   ├── dto.py             # Data transfer objects
│   └── mappers.py         # DTO to domain model mapping
├── scripts/               # Utility scripts
│   ├── dump_flashcards.py
│   ├── sync_flashcards.py
│   └── test_api.py
└── tests/                 # Test suite
    ├── test_flashcards_router.py
    └── test_flashcards_service.py
```

## Installation

### Prerequisites

- Python 3.10 or higher
- A Notion account with API access
- Notion integration token

### Setup

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd FlashcardGPT_api
   ```

2. **Install dependencies**:
   ```bash
   pip install -e .
   ```

   For development with testing:
   ```bash
   pip install -e ".[dev]"
   ```

3. **Configure environment variables**:
   
   Create a `secrets.env` file in the project root:
   ```env
   NOTION_API_KEY=your_notion_integration_token
   NOTION_PAGE_ID=your_default_page_id  # Optional
   NOTION_PAGE_TITLE=your_default_page_title  # Optional
   NOTION_SEARCH_LIMIT=10  # Optional, defaults to 10
   ```

   To get your Notion API key:
   - Go to https://www.notion.so/my-integrations
   - Create a new integration
   - Copy the Internal Integration Token
   - Share the Notion page with your integration

## Usage

### Running the API Server

Start the development server:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

Interactive API documentation (Swagger UI): `http://localhost:8000/docs`

### Docker

Build and run with your environment file:
```bash
docker build -t flashcardgpt-api .
docker run -p 8000:8000 --env-file ./secrets.env flashcardgpt-api
```

### API Endpoints

#### Health Check
```http
GET /health
```

#### List Flashcards
```http
GET /flashcards?empty_only=false&page_title=Optional+Page+Name
```
- `empty_only`: Boolean to return only toggles without backsides
- `page_title`: Optional Notion page name override

#### Create Flashcard
```http
POST /flashcards?page_title=Optional+Page+Name
Content-Type: application/json

- Body wrapper (object, required):
  - `flashcard`: single object `{ "frontside": "...", "backside": "..." }`
  - or `flashcards`: array `[ { "frontside": "...", "backside": "..." }, ... ]`
  - `frontside`/`backside` support simple Markdown (bold `**text**`, italic `*text*`, inline code `` `code` ``) and inline LaTeX `$...$` which are converted to Notion rich text.
```

#### Update Flashcard
```http
POST /flashcards/{block_id}?page_title=Optional+Page+Name
Content-Type: application/json

{
  "frontside": "Updated question",
  "backside": "Updated answer"
}
```

#### Bulk Update Flashcards
```http
POST /flashcards/bulk-update?page_title=Optional+Page+Name
Content-Type: application/json

{
  "updates": [
    { "block_id": "block-1", "frontside": "Q1", "backside": "A1" },
    { "block_id": "block-2", "frontside": "Q2", "backside": "A2" }
  ]
}
```
Notes:
- `frontside`/`backside` support simple Markdown (bold `**text**`, italic `*text*`, inline code `` `code` ``) and inline LaTeX `$...$` which are converted to Notion rich text.
```

### Example API Calls

Using `curl`:
```bash
# List all flashcards
curl http://localhost:8000/flashcards

# Create a new flashcard
curl -X POST http://localhost:8000/flashcards \
  -H "Content-Type: application/json" \
  -d '{"frontside": "What is FastAPI?", "backside": "A modern Python web framework"}'

# Update a flashcard
curl -X POST http://localhost:8000/flashcards/abc123 \
  -H "Content-Type: application/json" \
  -d '{"frontside": "Updated question", "backside": "Updated answer"}'
```

### Utility Scripts

The `scripts/` directory contains helpful utilities:

- **dump_flashcards.py**: Export flashcards from Notion
- **sync_flashcards.py**: Synchronize flashcards between environments
- **test_api.py**: Test API endpoints

## Testing

Run the test suite:
```bash
pytest
```

Run with coverage:
```bash
pytest --cov=app --cov=flashcards --cov=notion_gateway
```

## Architecture

The application follows a clean architecture pattern:

1. **API Layer** (`app/`): FastAPI routes, request/response models, and dependency injection
2. **Service Layer** (`flashcards/service.py`): Business logic and orchestration
3. **Repository Layer** (`flashcards/repository.py`): Data access abstraction
4. **Gateway Layer** (`notion_gateway/`): External Notion API integration

This separation ensures testability, maintainability, and clear separation of concerns.

## Configuration

Configuration is managed through environment variables using Pydantic Settings:

- `NOTION_API_KEY` (required): Your Notion integration token
- `NOTION_PAGE_ID` (optional): Default page ID to use
- `NOTION_PAGE_TITLE` (optional): Default page title to search for
- `NOTION_SEARCH_LIMIT` (optional): Maximum number of pages to search (default: 10)

You can override the default page on a per-request basis using the `page_title` query parameter.

## Error Handling

The API includes custom exception handling:

- `404`: Flashcard not found
- `422`: Validation error (invalid flashcard data)
- `502`: Notion gateway error (external API issues)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## License

This project is provided as-is for use with custom GPT applications.

## Support

For issues or questions, please open an issue on the GitHub repository.
