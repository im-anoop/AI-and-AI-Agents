
import os
import time
import httpx

from dotenv import load_dotenv
from google import genai
from google.genai import types, errors


# ============================================================
# STEP 1: Initialize Gemini client
# ============================================================

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL = "gemini-3.5-flash-lite"


# ============================================================
# STEP 2: Define chat configuration
# ============================================================

config = types.GenerateContentConfig(
    system_instruction="""
    You are a helpful technical assistant.

    Maintain conversation context and provide
    clear, practical explanations.
    """,
    max_output_tokens=2048
)


# ============================================================
# STEP 3: Create chat session
# ============================================================

chat = client.chats.create(
    model=MODEL,
    config=config
)


# ============================================================
# STEP 4: Start conversation
# ============================================================

print("=== Streaming Chat Assistant ===")

try:

    while True:

        prompt = input("\nYou: ").strip()

        if prompt.lower() == "exit":

            break

        if not prompt:

            continue


        # ====================================================
        # STEP 5: Capture history before generation
        # ====================================================

        # Preserve the existing valid conversation.
        # We can restore it if streaming fails.

        previous_history = list(
            chat.get_history(curated=True)
        )


        # ====================================================
        # STEP 6: Initialize request statistics
        # ====================================================

        start_time = time.perf_counter()

        first_text_time = None

        chunks = []

        usage = None

        finish_reason = None

        stream = None

        completed = False

        print("\nAI: ", end="", flush=True)


        # ====================================================
        # STEP 7: Start streaming conversation
        # ====================================================

        try:

            stream = chat.send_message_stream(prompt)

            for chunk in stream:

                if chunk.text:

                    if first_text_time is None:

                        first_text_time = time.perf_counter()

                    print(
                        chunk.text,
                        end="",
                        flush=True
                    )

                    chunks.append(chunk.text)

                # Retain the latest available token metadata.
                if chunk.usage_metadata is not None:

                    usage = chunk.usage_metadata

                # Track the latest finish reason.
                if chunk.candidates:

                    reason = chunk.candidates[0].finish_reason

                    if reason is not None:

                        finish_reason = reason


            # ================================================
            # STEP 8: Validate stream completion
            # ================================================

            completed = (
                bool(chunks)
                and finish_reason == types.FinishReason.STOP
            )


        # ====================================================
        # STEP 9: Handle streaming failures
        # ====================================================

        except errors.APIError as error:

            print(f"\nAPI Error: {error.code}")

        except httpx.TransportError:

            print("\nNetwork connection interrupted.")

        except KeyboardInterrupt:

            print("\nGeneration cancelled.")


        # ====================================================
        # STEP 10: Release stream resources
        # ====================================================

        finally:

            if stream is not None:

                close = getattr(stream, "close", None)

                if callable(close):

                    close()


        # ====================================================
        # STEP 11: Restore history after failed generation
        # ====================================================

        if not completed:

            # Recreate the chat using the last valid history.
            # This prevents partial responses from becoming
            # accepted conversation context.

            chat = client.chats.create(
                model=MODEL,
                config=config,
                history=previous_history
            )

            print("\nIncomplete response discarded from history.")

            continue


        # ====================================================
        # STEP 12: Accumulate the complete response
        # ====================================================

        full_response = "".join(chunks)

        total_time = time.perf_counter() - start_time


        # ====================================================
        # STEP 13: Display conversation statistics
        # ====================================================

        print("\n\n--- Request Statistics ---")

        print(f"Response Time: {total_time:.3f}s")

        if first_text_time is not None:

            print(
                f"First Text: "
                f"{first_text_time - start_time:.3f}s"
            )

        print("Response Characters:", len(full_response))

        print(
            "Stored Messages:",
            len(chat.get_history(curated=True))
        )

        if usage is not None:

            print(
                "Input Tokens:",
                usage.prompt_token_count
            )

            print(
                "Total Tokens:",
                usage.total_token_count
            )


except KeyboardInterrupt:

    print("\nApplication stopped.")


finally:

    client.close()
