from app.core.logger import get_logger
logger = get_logger(__name__)
from app.Workflow.state import LeadState
from app.services.llm_service import structured_llm
from app.Workflow.state import LeadState
from app.services.telegram_service import send_telegram_message
from app.services.scheduler_service import schedule_followup
from app.services.hubspot_service import (
    create_contact,
    find_contact_by_email,
    update_contact
)
import re

def validation_node(state: LeadState):
    if not state["name"].strip():
        return {"validation_status": "invalid"}

    if not state["message"].strip():
        return {"validation_status": "invalid"}

    phone = state["phone"].strip()

    if not re.fullmatch(r"\+?\d{10,15}", phone):
        return {"validation_status": "invalid"}

    return {"validation_status": "valid"}


def scoring_node(state: LeadState):
    """Calculate the lead qualification score."""

    score = 0

    if state["budget"] is not None:
        score += 30

    if state["location"]:
        score += 20

    if state["property_type"]:
        score += 20

    if state["move_in_time"]:
        score += 30

    if score >= 80:
        priority = "HIGH"
    elif score >= 50:
        priority = "MEDIUM"
    else:
        priority = "LOW"

    return {
        "score": score,
        "priority": priority
    }

def route_after_validation(state: LeadState):
    if state["validation_status"] == "valid":
        return  "extraction"

    return "end"


def crm_node(state: LeadState):
    crm_payload = {
        "firstname": state["name"],
        "phone": state["phone"],
        "email": state["email"],
        "lead_intent": state["intent"]
    }

    email = state["email"]

    if email:
        existing_contact = find_contact_by_email(email)
    else:
        existing_contact = None

    if existing_contact:
        contact = update_contact(
            existing_contact["id"],
            crm_payload
        )
        status = "updated"
        logger.info("Existing HubSpot contact updated")

    else:
        crm_payload["hs_lead_status"] = "NEW"

        contact = create_contact(crm_payload)
        status = "created"

        schedule_followup(contact["id"])

        logger.info("New HubSpot contact created and follow-up scheduled")

    logger.info(f"Contact ID: {contact['id']}")

    return {
        "crm_status": status,
        "crm_contact_id": contact["id"]
    }


def extraction_node(state: LeadState):
    """Extract real estate requirements using Gemini."""

    prompt = f"""
    You are a professional real estate assistant with experience
    in understanding customer requirements and property inquiries.

    Your task is to carefully analyze the customer's message
    and extract their real estate requirements.

    Customer message:
    {state['message']}

    Extract the following information:
    - intent: BUY or RENT
    - property_type: APARTMENT, VILLA, or another property type
    - location
    - bedrooms
    - budget
    - currency
    - move_in_time

   Important instructions:
  - Extract only information explicitly mentioned or clearly implied.
  - Never invent missing information.
  - If information is missing, return null.
  - Keep the extracted values accurate and concise.
  """

    extracted = structured_llm.invoke(prompt)

    return extracted.model_dump()
def notification_node(state: LeadState):

    message = f"""
🏠 NEW REAL ESTATE LEAD

Name: {state['name']}
Phone: {state['phone']}
Email: {state['email']}

Intent: {state['intent']}
Property: {state['property_type']}
Location: {state['location']}
Bedrooms: {state['bedrooms']}
Budget: {state['budget']} {state['currency']}
Move-in: {state['move_in_time']}

Score: {state['score']}/100
Priority: {state['priority']}

CRM Status: {state['crm_status']}
HubSpot ID: {state['crm_contact_id']}
"""

    send_telegram_message(message)

    logger.info("Telegram notification sent")

    return {"notification_status": "sent"}