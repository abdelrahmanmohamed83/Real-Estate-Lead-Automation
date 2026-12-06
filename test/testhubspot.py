from app.services.hubspot_service import create_contact

contact_data = {
    "firstname": "Ahmed Test",
    "phone": "01012345678",
    "lead_intent": "BUY"
}

result = create_contact(contact_data)

print("Contact created successfully!")
print("Contact ID:", result["id"])