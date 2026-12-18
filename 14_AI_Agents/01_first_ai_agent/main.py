
# ==========================================
# main.py
# ==========================================

from agent import AIAgent


def main():

    print("=" * 45)
    print("         MY FIRST GEMINI AI AGENT")
    print("=" * 45)

    # Create the AI Agent.
    agent = AIAgent(max_iterations=5)

    print("\nAsk me to check weather or perform calculations.")
    print("Type 'exit' to close the application.")

    while True:

        # Accept user request.
        user_goal = input("\n[USER] ")

        # Exit condition.
        if user_goal.lower().strip() == "exit":
            print("\n[AGENT] Goodbye!")
            break

        if not user_goal.strip():
            print("[AGENT] Please enter a request.")
            continue

        try:

            # Start agent execution.
            final_response = agent.run(user_goal)

            # Display final answer.
            print("\n========== FINAL ANSWER ==========")
            print(final_response)

        except Exception as error:

            print("\n[ERROR]", error)


if __name__ == "__main__":
    main()
