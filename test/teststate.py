from app.Workflow.state import LeadState

initial_state: LeadState = {
    "name": "Ahmed",
    "phone": "01012345678",
    "message": "Looking for a 3-bedroom apartment in Alexandria",

    "intent": None,
    "property_type": None,
    "location": None,
    "bedrooms": None,
    "budget": None,
    "currency": None,
    "move_in_time": None,

    "score": None,
    "priority": None
}

print(initial_state)