
from typing import TypedDict


class TravelState(TypedDict, total=False):

    # User requirements
    user_request: str
    start_location: str
    interests: str
    duration: int
    people: int
    budget: float

    # Agent outputs
    destinations: str
    selected_destination: str
    budget_analysis: str
    itinerary: str

    # LLM routing information
    next_agent: str
    routing_reason: str
    completed_agents: list[str]

    # Final output
    final_plan: str
    pdf_path: str
