"""End-to-end lead test against the running FastAPI application.

Run the API in one terminal, then run this module in another. Sending the
request through the API is important: its lifespan owns the scheduler that
will execute the follow-up job.
"""

from datetime import datetime
import os

import requests


API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")


def main():
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    lead = {
        "name": "Schedule Test Lead",
        "phone": "01052345678",
        "email": f"scheler-test-{timestamp}@example.com",
        "message": (
            "I want to buy a 3-bedroom apartment in Alexandria. "
            "My budget is 5 million EGP, and I want to move in within 2 months."
        ),
    }

    try:
        health = requests.get(f"{API_BASE_URL}/health", timeout=10)
        health.raise_for_status()

        response = requests.post(f"{API_BASE_URL}/leads", json=lead, timeout=90)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise SystemExit(
            f"Could not reach the FastAPI application at {API_BASE_URL}. "
            "Start it first with Uvicorn."
        ) from exc

    print("Lead submitted through FastAPI:")
    print(response.json())
    print("Check the API terminal for 'Follow-up scheduled' and, after the delay,")
    print("'Follow-up reminder sent' or 'Follow-up skipped'.")


if __name__ == "__main__":
    main()
