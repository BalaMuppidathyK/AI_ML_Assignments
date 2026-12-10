
from graph import build_travel_graph
from pdf_generator import generate_travel_pdf


def main():

    print("\n===================================")
    print("       AI TRAVEL PLANNER")
    print("       LANGGRAPH VERSION")
    print("===================================")

    # Get user requirements
    user_request = input(
        "\nEnter your travel requirements: "
    )

    # Build LangGraph workflow
    travel_app = build_travel_graph()

    # Initial shared state
    initial_state = {
        "user_request": user_request
    }

    print("\nExecuting LangGraph Agents...")

    # Execute the complete graph
    result = travel_app.invoke(initial_state)

    destinations = result.get("destinations", "")
    budget_analysis = result.get("budget_analysis", "")
    itinerary = result.get("itinerary", "")

    # Display final plan
    print("\n========== YOUR TRAVEL PLAN ==========\n")

    if destinations:
        print("\nDESTINATION RECOMMENDATIONS\n")
        print(destinations)

    if budget_analysis:
        print("\nBUDGET ANALYSIS\n")
        print(budget_analysis)

    if itinerary:
        print("\nTRAVEL ITINERARY\n")
        print(itinerary)

    # Combine available agent outputs for PDF generation
    plan_sections = ["AI TRAVEL PLAN"]

    if destinations:
        plan_sections.append(
            "===================================\n"
            "DESTINATION RECOMMENDATIONS\n"
            "===================================\n\n"
            f"{destinations}"
        )

    if budget_analysis:
        plan_sections.append(
            "===================================\n"
            "\n BUDGET ANALYSIS\n"
            "\n===================================\n\n"
            f"{budget_analysis}"
        )

    if itinerary:
        plan_sections.append(
            "===================================\n"
            "TRAVEL ITINERARY\n"
            "===================================\n\n"
            f"{itinerary}"
        )

    final_plan = "\n\n".join(plan_sections)

    # Generate PDF
    print("\nGenerating Travel Plan PDF...")

    pdf_path = generate_travel_pdf(final_plan)

    print("\n===================================")
    print("TRAVEL PLAN GENERATED SUCCESSFULLY!")
    print("PDF Location:", pdf_path)
    print("===================================")


if __name__ == "__main__":
    main()
