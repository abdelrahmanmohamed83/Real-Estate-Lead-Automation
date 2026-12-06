from langgraph.graph import StateGraph, START, END

from app.Workflow.state import LeadState
from app.Workflow.nodes import (
    validation_node,
    extraction_node,
    scoring_node,
    route_after_validation,
    crm_node,
    notification_node
)

builder = StateGraph(LeadState)

# Register nodes
builder.add_node("validation", validation_node)
builder.add_node("extraction", extraction_node)
builder.add_node("scoring", scoring_node)
builder.add_node("crm", crm_node)
builder.add_node("notification", notification_node)
# Define execution flow
builder.add_edge(START, "validation")

# Conditional routing
builder.add_conditional_edges(
    "validation",
    route_after_validation,
    {
         "extraction": "extraction",
        "end": END
    }
)

builder.add_edge("extraction", "scoring")
builder.add_edge("scoring", "crm")
builder.add_edge("crm", "notification")
builder.add_edge("notification", END)

lead_graph = builder.compile()