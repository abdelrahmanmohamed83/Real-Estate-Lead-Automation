import requests
from app.core.config import HUBSPOT_ACCESS_TOKEN
from app.core.logger import get_logger

logger = get_logger(__name__)

BASE_URL = "https://api.hubapi.com"

headers = {
    "Authorization": f"Bearer {HUBSPOT_ACCESS_TOKEN}",
    "Content-Type": "application/json"
}


def create_contact(contact_data: dict):
    url = f"{BASE_URL}/crm/v3/objects/contacts"

    response = requests.post(
        url,
        headers=headers,
        json={"properties": contact_data}
    )
    
    response.raise_for_status()
    logger.info("HubSpot contact created successfully")

    return response.json()
def find_contact_by_email(email: str):
    url = f"{BASE_URL}/crm/v3/objects/contacts/search"

    payload = {
        "filterGroups": [
            {
                "filters": [
                    {
                        "propertyName": "email",
                        "operator": "EQ",
                        "value": email
                    }
                ]
            }
        ],
        "properties": ["email"],
        "limit": 1
    }

    response = requests.post(
        url,
        headers=headers,
        json=payload
    )
    response.raise_for_status()
    logger.info("Existing HubSpot contact found")

    results = response.json()["results"]

    if results:
        return results[0]

    return None
def update_contact(contact_id: str, contact_data: dict):
    url = f"{BASE_URL}/crm/v3/objects/contacts/{contact_id}"

    response = requests.patch(
        url,
        headers=headers,
        json={"properties": contact_data}
    )
    response.raise_for_status()
    logger.info("HubSpot contact updated successfully")

    return response.json()
def get_contact_by_id(contact_id: str):
    response = requests.get(
        f"{BASE_URL}/crm/v3/objects/contacts/{contact_id}",
        headers=headers,
        params={"properties": "firstname,hs_lead_status"}
    )

    response.raise_for_status()

    return response.json()