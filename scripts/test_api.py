import requests

BASE_URL = "http://localhost:80/"
PAGE_TITLE = "API Testing site"


def main() -> None:
    # Health check
    health = requests.get(f"{BASE_URL}/health", timeout=5)
    print("Health:", health.status_code, health.json())

    # List flashcards
    res = requests.get(f"{BASE_URL}/flashcards", params={"page_title": PAGE_TITLE}, timeout=15)
    print_response("List flashcards", res)

    # Bulk create flashcards with Markdown and LaTeX
    bulk_create = {
        "flashcards": [
            {"frontside": "**Bold front**", "backside": "Back with *italic* and `code`"},
            {"frontside": "Math front $a^2 + b^2 = c^2$", "backside": "Inline math $E=mc^2$"},
        ]
    }
    created = requests.post(
        f"{BASE_URL}/flashcards",
        params={"page_title": PAGE_TITLE},
        json=bulk_create,
        timeout=20,
    )
    created_body = print_response("Bulk Created", created)
    created_ids = [
        item.get("block_id") for item in created_body if isinstance(item, dict) and item.get("block_id")
    ]

    # Bulk update the created flashcards
    if created_ids:
        updates = {
            "updates": [
                {"block_id": created_ids[0], "frontside": "Updated **bold**", "backside": "Updated `code`"},
                (
                    {"block_id": created_ids[1], "frontside": "Updated math $x=y$", "backside": "Back *italic*"}
                    if len(created_ids) > 1
                    else None
                ),
            ]
        }
        # Filter out None if only one card
        updates["updates"] = [u for u in updates["updates"] if u]

        updated = requests.post(
            f"{BASE_URL}/flashcards/bulk-update",
            params={"page_title": PAGE_TITLE},
            json=updates,
            timeout=20,
        )
        print_response("Bulk Updated", updated)
    else:
        print("\nNo block_id returned; skipping bulk update test.")

    # Final list to confirm writes
    final_list = requests.get(f"{BASE_URL}/flashcards", params={"page_title": PAGE_TITLE}, timeout=15)
    print_response("List after updates", final_list)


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
