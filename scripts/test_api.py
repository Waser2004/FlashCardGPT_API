import requests

BASE_URL = "https://flashcardgpt-api.onrender.com/"


def main() -> None:
    # Health check
    health = requests.get(f"{BASE_URL}/health", timeout=5)
    print("Health:", health.status_code, health.json())

    # List flashcards
    res = requests.get(f"{BASE_URL}/flashcards", params={"page_title": "API Testing site"}, timeout=10)
    print_response("List flashcards", res)

    # Create flashcard
    new_card = {"flashcard": {"frontside": "Test front", "backside": "Test back"}}
    created = requests.post(
        f"{BASE_URL}/flashcards",
        params={"page_title": "API Testing site"},
        json=new_card,
        timeout=10,
    )
    created_body = print_response("Created", created)
    first_created = created_body[0] if isinstance(created_body, list) and created_body else None
    block_id = first_created.get("block_id") if isinstance(first_created, dict) else None

    # Update flashcard if we got an id back
    if block_id:
        update_payload = {"frontside": "Updated front", "backside": "Updated back"}
        updated = requests.post(
            f"{BASE_URL}/flashcards/{block_id}",
            params={"page_title": "API Testing site"},
            json=update_payload,
            timeout=10,
        )
        print_response("Updated", updated)
    else:
        print("\nNo block_id returned; skipping update test.")


def print_response(label: str, response: requests.Response):
    """Print a response, handling non-JSON bodies gracefully."""
    try:
        body = response.json()
    except Exception:
        body = response.text
    print(f"\n{label}: {response.status_code}", body)
    return body


if __name__ == "__main__":
    main()
