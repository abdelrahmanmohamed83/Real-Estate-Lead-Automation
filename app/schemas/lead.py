
from pydantic import BaseModel, Field
from typing import Optional


class IncomingLead(BaseModel):
    name: str
    email: Optional[str] = None
    phone: str
    message: str


class ExtractedLead(BaseModel):
    intent: str = Field(description="BUY or RENT")
    property_type: str = Field(description="APARTMENT, VILLA, or other")
    location: str
    bedrooms: Optional[int] = None
    budget: Optional[float] = None
    currency: Optional[str] = None
    move_in_time: Optional[str] = None


class LeadScore(BaseModel):
    score: int = Field(ge=0, le=100)
    priority: str = Field(description="HIGH, MEDIUM, or LOW")
