
import os
import truststore

truststore.inject_into_ssl()

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from state import TravelState


# Load Gemini API configuration
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("Gemini API key not found in .env file!")

MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

# Initialize Gemini LLM
llm = ChatGoogleGenerativeAI(
    model=MODEL_NAME,
    google_api_key=API_KEY,
    temperature=0.3
)


# --------------------------------
# Convert Gemini Response to Text
# --------------------------------

def extract_text(response):

    content = response.content

    if isinstance(content, str):
        return content

    if isinstance(content, list):

        return "\n".join(
            block["text"]
            for block in content
            if isinstance(block, dict)
            and "text" in block
        )

    return str(content)


# --------------------------------
# 1. Destination Agent
# --------------------------------

def destination_agent(state: TravelState):

    prompt = f"""
    You are an expert Travel Destination Agent.

    Analyze the user's travel requirements:

    {state['user_request']}

    Recommend 3 suitable destinations.

    Select the best destination based on the user's
    starting location, budget, interests and duration.

    IMPORTANT:
    Your FIRST line must follow this exact format:
    SELECTED_DESTINATION: Destination Name

    After that, explain the 3 recommendations,
    their attractions and why they are suitable.
    """

    
    response = llm.invoke(prompt)

    # Convert Gemini response into a string
    result = extract_text(response)

    selected_destination = "Not identified"


    for line in result.splitlines():
        if line.strip().upper().startswith("SELECTED_DESTINATION:"):
            selected_destination = line.split(":", 1)[1].strip()
            break

    return {
        "destinations": result,
        "selected_destination": selected_destination
    }


# --------------------------------
# 2. Budget Agent
# --------------------------------

def budget_agent(state: TravelState):

    prompt = f"""
    You are a Travel Budget Estimation Agent.

    User requirements:
    {state['user_request']}

    Selected destination:
    {state['selected_destination']}

    Estimate expenses under these categories:

    1. Transportation
    2. Accommodation
    3. Food
    4. Sightseeing
    5. Miscellaneous expenses

    Calculate the total estimated cost.

    Compare it with the user's available budget.

    Clearly state whether the trip is within budget.

    Use Indian Rupees (INR).
    Give practical estimates, not live quotations.
    """

    response = llm.invoke(prompt)

    return {
        "budget_analysis": extract_text(response)
    }


# --------------------------------
# 3. Itinerary Agent
# --------------------------------

def itinerary_agent(state: TravelState):

    prompt = f"""
    You are a Travel Itinerary Planning Agent.

    User requirements:
    {state['user_request']}

    Selected destination:
    {state['selected_destination']}

    Prepare a detailed day-wise itinerary.

    For each day, include:

    1. Morning activities
    2. Afternoon activities
    3. Evening activities

    Include popular attractions and activities
    based on the user's interests.

    Keep the itinerary practical and organized.
    """

    response = llm.invoke(prompt)

    return {
        "itinerary": extract_text(response)
    }
