from typing import TypedDict, Optional


class LeadState(TypedDict):

    # Original lead information
    name: str
    phone: str
    email: Optional[str]
    message: str

    # Extracted information
    intent: Optional[str]
    property_type: Optional[str]
    location: Optional[str]
    bedrooms: Optional[int]
    budget: Optional[float]
    currency: Optional[str]
    move_in_time: Optional[str]

    # Qualification
    score: Optional[int]
    priority: Optional[str]
    validation_status: Optional[str]
    crm_status: Optional[str]
    crm_contact_id: Optional[str]
    notification_status: Optional[str]