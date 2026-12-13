
import logging
import time

from contextlib import closing

from services.chat_service import (
    ChatService,
    ChatServiceError
)


# ============================================================
# STEP 1: Configure application logging
# ============================================================

logging.basicConfig(
    level=logging.WARNING,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


# ============================================================
# STEP 2: Display available chat sessions
# ============================================================

def display_sessions(service):

    sessions = service.list_sessions()

    if not sessions:

        print("No chat sessions available.")

        return []

    print("\n--- Available Conversations ---")

    for index, session in enumerate(
        sessions,
        start=1
    ):

        print(
            f"{index}. {session.title} "
            f"| Turns: {session.statistics.turns}"
        )

    return sessions


# ============================================================
# STEP 3: Select a conversation
# ============================================================

def select_session(service):

    sessions = display_sessions(service)

    if not sessions:

        return None

    try:

        choice = int(
            input("Select conversation: ")
        )

        if 1 <= choice <= len(sessions):

            return sessions[choice - 1]

        print("Invalid conversation selection.")

    except ValueError:

        print("Please enter a valid number.")

    return None


# ============================================================
# STEP 4: Display conversation history
# ============================================================

def display_history(service, session):

    history = service.get_history(
        session.session_id
    )

    if not history:

        print("Conversation history is empty.")

        return

    print(f"\n--- {session.title}: History ---")

    for message in history:

        role = (
            "You"
            if message.role == "user"
            else "AI"
        )

        for part in message.parts or []:

            if part.text:

                print(f"\n{role}: {part.text}")


# ============================================================
# STEP 5: Display session statistics
# ============================================================

def display_statistics(service, session):

    stats = session.statistics

    history = service.get_history(
        session.session_id
    )

    print("\n--- Conversation Statistics ---")

    print("Session:", session.title)

    print("Session ID:", session.session_id)

    print("Created:", session.created_at)

    print("Last Updated:", session.updated_at)

    print("Completed Turns:", stats.turns)

    print("Failed Requests:", stats.failed_requests)

    print("Stored Messages:", len(history))

    print("Input Tokens:", stats.input_tokens)

    print("Output Tokens:", stats.output_tokens)

    print("Thinking Tokens:", stats.thinking_tokens)

    print("Recorded Total Tokens:", stats.total_tokens)

    print("Missing Usage:", stats.missing_usage_count)


# ============================================================
# STEP 6: Open a conversation
# ============================================================

def open_conversation(service, session):

    print(f"\n=== Conversation: {session.title} ===")

    print("Commands: history, stats, clear, back")

    # Streaming is enabled by default.
    streaming_enabled = True

    print("Type 'mode' to toggle streaming.")

    while True:

        prompt = input("\nYou: ").strip()

        if not prompt:

            continue

        command = prompt.lower()


        # ====================================================
        # STEP 7: Handle conversation commands
        # ====================================================

        if command == "back":

            break

        if command == "history":

            display_history(service, session)

            continue

        if command == "stats":

            display_statistics(service, session)

            continue

        if command == "clear":

            service.clear_history(
                session.session_id
            )

            print("Conversation context cleared.")

            continue

        if command == "mode":

            streaming_enabled = not streaming_enabled

            print(
                "Streaming Enabled:",
                streaming_enabled
            )

            continue


        # ====================================================
        # STEP 8: Generate conversational response
        # ====================================================

        start_time = time.perf_counter()

        try:

            if streaming_enabled:

                print("\nAI: ", end="", flush=True)

                # closing() ensures the service generator
                # is closed when iteration is interrupted.

                with closing(
                    service.stream_message(
                        session.session_id,
                        prompt
                    )
                ) as stream:

                    for chunk in stream:

                        print(
                            chunk,
                            end="",
                            flush=True
                        )

                print()

            else:

                response = service.send_message(
                    session.session_id,
                    prompt
                )

                print("\nAI:", response)

            elapsed = (
                time.perf_counter() - start_time
            )

            print(
                f"\nResponse Time: {elapsed:.3f}s"
            )

        except ChatServiceError as error:

            print(f"\nRequest failed: {error}")

        except KeyboardInterrupt:

            print("\nGeneration cancelled.")


# ============================================================
# STEP 9: Define main application
# ============================================================

def main():

    try:

        service = ChatService()

    except ChatServiceError as error:

        print("Startup failed:", error)

        return

    print("=== Multi-Session Conversational AI ===")

    try:

        while True:

            print("\n1. Create New Conversation")

            print("2. Open Existing Conversation")

            print("3. List All Conversations")

            print("4. Delete Conversation")

            print("5. Exit")

            choice = input(
                "\nSelect option: "
            ).strip()


            # ================================================
            # STEP 10: Create new conversation
            # ================================================

            if choice == "1":

                title = input(
                    "Conversation title: "
                ).strip()

                try:

                    session = service.create_session(
                        title
                    )

                    open_conversation(
                        service,
                        session
                    )

                except ChatServiceError as error:

                    print(error)


            # ================================================
            # STEP 11: Open existing conversation
            # ================================================

            elif choice == "2":

                session = select_session(service)

                if session is not None:

                    open_conversation(
                        service,
                        session
                    )


            # ================================================
            # STEP 12: List all conversations
            # ================================================

            elif choice == "3":

                display_sessions(service)


            # ================================================
            # STEP 13: Delete a conversation
            # ================================================

            elif choice == "4":

                session = select_session(service)

                if session is not None:

                    confirmation = input(
                        f"Delete '{session.title}'? (y/n): "
                    ).strip().lower()

                    if confirmation == "y":

                        service.delete_session(
                            session.session_id
                        )

                        print("Conversation deleted.")


            # ================================================
            # STEP 14: Exit application
            # ================================================

            elif choice == "5":

                break

            else:

                print("Invalid selection.")


    except (KeyboardInterrupt, EOFError):

        print("\nApplication stopped.")


    # ========================================================
    # STEP 15: Release resources
    # ========================================================

    finally:

        service.close()

        print("\nApplication closed.")


if __name__ == "__main__":

    main()
