from app.schemas.lead import IncomingLead, ExtractedLead, LeadScore

lead = IncomingLead(
    name="Ahmed",
    phone="01012345678",
    message="Looking for an apartment in Alexandria"
)

print(lead.model_dump())

extracted = ExtractedLead(
    intent="BUY",
    property_type="APARTMENT",
    location="Alexandria",
    bedrooms=3,
    budget=5000000,
    currency="EGP"
)

print(extracted.model_dump())

score = LeadScore(score=100, priority="HIGH")

print(score.model_dump())