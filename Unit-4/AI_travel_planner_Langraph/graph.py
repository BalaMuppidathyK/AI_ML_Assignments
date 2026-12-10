
import re

from langgraph.graph import StateGraph, START, END

from state import TravelState

from agent import (
    llm,
    destination_agent,
    budget_agent,
    itinerary_agent
)


# --------------------------------
# Gemini Intelligent Decision Agent
# --------------------------------

def decision_agent(state: TravelState):

    print("\nGemini Decision Agent Started...")

    completed = state.get("completed_agents", [])
    required = state.get("required_agents")
    state_update = {}

    # STEP 1: Understand which agents are required
    if required is None:

        prompt = f"""
        You are an intelligent AI Travel Planner controller.

        Analyze this user request:
        {state.get('user_request', '')}

        Available agents:
        1. destination
        2. budget
        3. itinerary

        Decide which agents are actually required.

        RULES:
        - If the user asks for destination suggestions,
          include destination.
        - If the user asks for expense estimation,
          include budget.
        - If the user asks for a schedule or itinerary,
          include itinerary.
        - If the user requests a complete travel plan,
          include all three.
        - If the user already specifies a destination,
          do not unnecessarily include destination.
        - If budget or itinerary is requested but no
          destination is specified, include destination first.
        - Return agents in a logical execution order.

        Return EXACTLY this format:

        REQUIRED_AGENTS: destination,budget,itinerary
        SELECTED_DESTINATION: Ooty
        """

        response = llm.invoke(prompt)

        result = response.content

        if not isinstance(result, str):
            result = "\n".join(
                block["text"]
                for block in result
                if isinstance(block, dict) and "text" in block
            )

        required = []

        selected_destination = state.get("selected_destination", "")

        # Handle unexpected line breaks in Gemini response
        agents_match = re.search(
            r"REQUIRED[_\s]*AGENTS\s*:\s*([^\n]+)",
            result,
            re.IGNORECASE
        )

        if agents_match:

            required = [
                agent.strip().lower()
                for agent in agents_match.group(1).split(",")
                if agent.strip().lower() in [
                    "destination", "budget", "itinerary"
                ]
            ]

        destination_match = re.search(
            r"SELECTED_DESTINATION\s*:\s*([^\n]+)",
            result,
            re.IGNORECASE
        )

        if destination_match:

            value = destination_match.group(1).strip()

            if value and value.lower() not in [
                "none", "not specified", "not applicable"
            ]:
                selected_destination = value

        # Enforce destination dependency
        if (
            any(agent in required for agent in ["budget", "itinerary"])
            and not selected_destination
            and "destination" not in required
        ):
            required.insert(0, "destination")

        if not required:
            raise ValueError(
                f"Gemini did not return valid required agents: {result}"
            )

        print("\nRequired Agents:", required)

        state_update = {
            "required_agents": required
        }

        if selected_destination:
            state_update["selected_destination"] = selected_destination

        state = {**state, **state_update}

    # STEP 2: Find remaining agents
    remaining = [
        agent for agent in required
        if agent not in completed
    ]

    # STEP 3: Finish if all agents completed
    if not remaining:

        print("All required agents completed.")

        return {
            **state_update,
            "next_agent": "finish",
            "routing_reason": "All requested tasks completed."
        }

    # STEP 4: Ask Gemini to select the next agent
    prompt = f"""
    You are an intelligent workflow controller.

    User request:
    {state.get('user_request', '')}

    Required agents:
    {required}

    Completed agents:
    {completed}

    Available next agents:
    {remaining}

    Select the most appropriate next agent.

    Rules:
    - Select only from available next agents.
    - Never repeat completed agents.
    - Destination must execute before budget or itinerary
      whenever destination selection is required.

    Return EXACTLY:

    AGENT: destination
    REASON: Explanation
    """

    response = llm.invoke(prompt)

    result = response.content

    if not isinstance(result, str):
        result = "\n".join(
            block["text"]
            for block in result
            if isinstance(block, dict) and "text" in block
        )

    next_agent = None
    routing_reason = "Selected by Gemini."

    for line in result.splitlines():

        if line.strip().upper().startswith("AGENT:"):
            candidate = line.split(":", 1)[1].strip().lower()

            if candidate in remaining:
                next_agent = candidate

        elif line.strip().upper().startswith("REASON:"):
            routing_reason = line.split(":", 1)[1].strip()

    if next_agent is None:
        raise ValueError(
            f"Invalid Gemini routing decision: {result}"
        )

    print("\nGemini Routing Decision:")
    print(result)

    return {
        **state_update,
        "next_agent": next_agent,
        "routing_reason": routing_reason
    }


# --------------------------------
# Agent Execution Wrappers
# --------------------------------

def run_destination(state: TravelState):

    print("\nDestination Agent Started...")

    result = destination_agent(state)

    completed = list(state.get("completed_agents", []))
    completed.append("destination")

    return {
        **result,
        "completed_agents": completed
    }


def run_budget(state: TravelState):

    print("\nBudget Agent Started...")

    result = budget_agent(state)

    completed = list(state.get("completed_agents", []))
    completed.append("budget")

    return {
        **result,
        "completed_agents": completed
    }


def run_itinerary(state: TravelState):

    print("\nItinerary Agent Started...")

    result = itinerary_agent(state)

    completed = list(state.get("completed_agents", []))
    completed.append("itinerary")

    return {
        **result,
        "completed_agents": completed
    }


# --------------------------------
# Conditional Router
# --------------------------------

def route_request(state: TravelState):

    return state["next_agent"]


# --------------------------------
# Build LangGraph Workflow
# --------------------------------

def build_travel_graph():

    workflow = StateGraph(TravelState)

    # Register nodes
    workflow.add_node("decision", decision_agent)

    workflow.add_node("destination", run_destination)
    workflow.add_node("budget", run_budget)
    workflow.add_node("itinerary", run_itinerary)

    # Start with Gemini
    workflow.add_edge(START, "decision")

    # Gemini dynamically selects the next agent
    workflow.add_conditional_edges(
        "decision",
        route_request,
        {
            "destination": "destination",
            "budget": "budget",
            "itinerary": "itinerary",
            "finish": END
        }
    )

    # After every agent, return to Gemini
    workflow.add_edge("destination", "decision")
    workflow.add_edge("budget", "decision")
    workflow.add_edge("itinerary", "decision")

    return workflow.compile()
