
# ============================================================
# SMART MULTI-AGENT AI ASSISTANT
# ============================================================
# Application entry point.
# The user interacts with the Supervisor Agent.
# ============================================================

from supervisor_agent import run_supervisor_agent


def main():

    print("\n" + "=" * 60)
    print("          SMART MULTI-AGENT AI ASSISTANT")
    print("=" * 60)

    print("\nI can help you with:")
    print("1. Weather information")
    print("2. Mathematical calculations")
    print("3. General knowledge")
    print("4. Complex requests requiring multiple agents")

    print("\nType 'exit' or 'quit' to close the application.")

    print("\n" + "-" * 60)

    while True:

        user_query = input("\nYou: ").strip()

        # Exit the application.
        if user_query.lower() in ["exit", "quit"]:
            print("\nAssistant: Goodbye!")
            break

        # Ignore empty messages.
        if not user_query:
            continue

        try:

            # Send every request to the Supervisor.
            response = run_supervisor_agent(user_query)

            print("\n" + "=" * 60)
            print("[FINAL RESPONSE]")
            print("=" * 60)

            print("\nAssistant:", response)

        except KeyboardInterrupt:

            print("\n\nAssistant: Application interrupted.")
            break

        except Exception as error:

            print("\n[APPLICATION ERROR]")
            print("Something went wrong:", error)


if __name__ == "__main__":
    main()
