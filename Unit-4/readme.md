# AI Travel Planner – Multi-Agent System using LangGraph

An AI-powered travel planning application that uses multiple intelligent agents to generate personalized travel recommendations, estimate trip expenses, and create day-wise itineraries. Built using **Python, Google Gemini API, and LangGraph**, the system intelligently selects and executes only the agents required for a user's request and generates a structured PDF travel report.

## Project Overview

Planning a trip involves multiple tasks, such as selecting destinations, estimating expenses, and preparing an itinerary.

The **AI Travel Planner** simplifies this process through a multi-agent architecture. Each agent is responsible for a specific task, while LangGraph manages the workflow and agent execution.

The system uses Google Gemini as the LLM to understand user requirements, decide which agents are necessary, and determine the execution sequence.

## Key Features

- **Destination Recommendation:** Suggests suitable travel destinations based on the user's starting location and interests.
- **Budget Estimation:** Estimates transportation, accommodation, food, sightseeing, and miscellaneous expenses.
- **Itinerary Generation:** Creates a structured day-wise travel plan.
- **Intelligent Agent Selection:** Automatically identifies which agents are required based on the user's request.
- **Dynamic Agent Routing:** Uses Gemini-based decision-making to determine the next agent.
- **Conditional Execution:** Executes only the necessary agents instead of running every agent for every request.
- **PDF Report Generation:** Generates a downloadable PDF travel report using ReportLab.

## Multi-Agent Architecture

The project consists of three specialized agents and one decision-making component.

### 1. Destination Agent
- Understands the user's travel preferences.
- Recommends suitable destinations.
- Identifies a selected destination for further planning.

### 2. Budget Agent
- Estimates the overall travel expenses.
- Breaks down costs into different categories.
- Checks the estimated expenses against the user's budget.

### 3. Itinerary Agent
- Prepares a day-wise travel schedule.
- Suggests activities and places to visit.
- Considers the trip duration and user interests.

### 4. Gemini Decision Agent
- Analyzes the user's request.
- Identifies the required agents.
- Selects the next agent dynamically.
- Tracks completed agents and determines when the workflow should finish.

## Workflow

1. User provides travel requirements.
2. Gemini Decision Agent analyzes the request.
3. The system identifies the required agents.
4. LangGraph routes the request to the appropriate agent.
5. The selected agent processes the task.
6. The decision agent determines whether another agent is required.
7. The workflow continues until all required agents are completed.
8. The final travel plan is generated as a PDF report.

## Architecture Diagram

```mermaid
flowchart TD
    A([User Input]) --> B[Gemini Decision Agent]
    B --> C{Select Required Agent}
    C --> D[Destination Agent]
    C --> E[Budget Agent]
    C --> F[Itinerary Agent]
    D --> G[Gemini Decision Agent]
    E --> G
    F --> G
    G --> H{All Required Agents Completed?}
    H -- No --> C
    H -- Yes --> I[Generate Final Travel Plan]
    I --> J[PDF Generator]
    J --> K([Travel Plan PDF])
```

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Google Gemini API | LLM-based reasoning and decision-making |
| LangGraph | Multi-agent workflow orchestration |
| LangChain Google GenAI | Gemini model integration |
| ReportLab | PDF report generation |
| Python-dotenv | Environment variable management |

## Project Structure

```text
AI_travel_planner_Langraph/
│
├── main.py              # Main application entry point
├── agents.py            # Destination, Budget and Itinerary agents
├── graph.py             # LangGraph workflow and routing logic
├── state.py             # Shared state definition
├── pdf_generator.py     # PDF report generation
├── .env                 # API key and model configuration
├── .gitignore           # Files excluded from Git
│
└── output/
    └── Travel_Plan.pdf  # Generated travel report
```

## Installation and Setup

### Prerequisites

- Python 3.10 or above
- Google Gemini API key
- Git

### Step 1: Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
```

```bash
cd AI_travel_planner_Langraph
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment on Windows:

```bash
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install langgraph langchain-google-genai python-dotenv reportlab truststore
```

### Step 4: Configure Environment Variables

Create a `.env` file in the project root directory.

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Replace `your_gemini_api_key` with your actual Google Gemini API key.

**Important:** Never upload your `.env` file or expose your API key on GitHub.

### Step 5: Run the Application

```bash
python main.py
```

Enter your travel requirements when prompted. The system will process the request using the required agents and generate the travel report.

## Sample User Input

```text
Plan a 3-day trip for 2 people with a total budget
of Rs.15000 starting from Coimbatore.

My interests are nature, waterfalls and adventure.

Suggest destinations, estimate expenses and
prepare an itinerary.
```

## Intelligent Agent Selection – Example Scenarios

| User Request | Agents Executed |
|---|---|
| Suggest nature and waterfall destinations from Coimbatore. | Destination Agent |
| Estimate expenses for a 3-day trip to Ooty for 2 people. | Budget Agent |
| Prepare a complete trip plan with destinations, budget and itinerary. | All Three Agents |

The system avoids unnecessary agent execution by selecting agents according to the user's requirements.

## Output

The application generates a PDF report containing the travel planning information produced by the agents.

Generated report location:

```text
output/Travel_Plan.pdf
```

## Testing

The application was tested with three different scenarios:

- **Test A – Destination Only:** Successfully generated destination recommendations.
- **Test B – Budget Only:** Successfully generated a travel expense estimation.
- **Test C – Complete Travel Plan:** Successfully executed all required agents and generated the complete travel plan PDF.

## Future Enhancements

- Integration with real-time weather and travel APIs.
- Hotel and transportation booking integration.
- Interactive web-based user interface.
- Maps and route optimization.
- Real-time travel cost updates.

## Author

**Developed as an AI and Machine Learning project using Python, Google Gemini, and LangGraph.**

---

*This project demonstrates the implementation of an LLM-powered multi-agent system with intelligent decision-making, dynamic workflow orchestration, and automated PDF report generation.*
