
# ============================================================
# main.py
# SMART AI UTILITY AGENT - INTERACTIVE CLI
# ============================================================

# Import the agent function from agent.py
from agent import ask_agent


# ============================================================
# 1. DISPLAY APPLICATION HEADER
# ============================================================

def display_header():

    print("\n" + "=" * 55)
    print("          SMART AI UTILITY AGENT")
    print("=" * 55)

    print("\nI can help you with:")
    print("1. Weather information")
    print("2. Mathematical calculations")
    print("3. General questions")

    print("\nType 'exit' or 'quit' to close the application.")
    print("-" * 55)


# ============================================================
# 2. MAIN APPLICATION LOOP
# ============================================================

def main():

    # Display the application header
    display_header()

    # Continue accepting user questions
    while True:

        # Read user input
        user_input = input("\nYou: ").strip()

        # Handle empty input
        if not user_input:
            print("Please enter a question.")
            continue

        # Handle exit commands
        if user_input.lower() in ["exit", "quit"]:
            print("\nAgent: Goodbye! Have a great day.")
            break

        try:

            # Send the user's question to our AI Agent
            response = ask_agent(user_input)

            # Display Gemini's final response
            print("\nAgent:", response)

        except Exception as error:

            # Prevent the application from crashing
            # when an API or execution error occurs.
            print("\nAgent Error:", error)


# ============================================================
# 3. APPLICATION ENTRY POINT
# ============================================================

# Run main() only when this file is executed directly.
if __name__ == "__main__":
    main()
