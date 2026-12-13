
import os

from dotenv import load_dotenv
from google import genai
from google.genai import errors


# STEP 1: Initialize Gemini client
load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL = "gemini-3.5-flash-lite"


# STEP 2: Create a chat session
chat = client.chats.create(model=MODEL)


# STEP 3: Initialize cumulative statistics
total_input_tokens = 0

total_output_tokens = 0

total_thinking_tokens = 0

total_tokens = 0

turn_count = 0

missing_usage_count = 0


# STEP 4: Define illustrative API pricing
# Replace these values with applicable model pricing.
INPUT_PRICE = 0.25

OUTPUT_PRICE = 1.50


# STEP 5: Start continuous conversation
print("=== Conversation Token Tracker ===")

try:

    while True:

        prompt = input("\nYou: ").strip()

        if prompt.lower() == "exit":

            break

        if not prompt:

            continue

        try:

            # STEP 6: Generate conversational response
            response = chat.send_message(prompt)

            turn_count += 1

            print("\nAI:", response.text)

            usage = response.usage_metadata

            if usage is None:

                missing_usage_count += 1

                print("Token metadata unavailable.")

                continue


            # STEP 7: Extract request-level token usage
            input_tokens = usage.prompt_token_count or 0

            output_tokens = (
                usage.candidates_token_count or 0
            )

            thinking_tokens = (
                usage.thoughts_token_count or 0
            )

            request_tokens = usage.total_token_count or 0


            # STEP 8: Update cumulative token consumption
            total_input_tokens += input_tokens

            total_output_tokens += output_tokens

            total_thinking_tokens += thinking_tokens

            total_tokens += request_tokens


            # STEP 9: Calculate estimated request cost
            request_cost = (
                input_tokens / 1_000_000 * INPUT_PRICE
                +
                (output_tokens + thinking_tokens)
                / 1_000_000 * OUTPUT_PRICE
            )


            # STEP 10: Calculate estimated session cost
            session_cost = (
                total_input_tokens
                / 1_000_000 * INPUT_PRICE
                +
                (total_output_tokens + total_thinking_tokens)
                / 1_000_000 * OUTPUT_PRICE
            )


            # STEP 11: Display conversation statistics
            print("\n--- Conversation Statistics ---")

            print("Turns:", turn_count)

            print(
                "Stored Messages:",
                len(chat.get_history(curated=True))
            )

            print("Current Input Tokens:", input_tokens)

            print("Current Output Tokens:", output_tokens)

            print("Current Thinking Tokens:", thinking_tokens)

            print("Cumulative Input Tokens:", total_input_tokens)

            print("Cumulative Total Tokens:", total_tokens)

            print(f"Request Cost: ${request_cost:.6f}")

            print(f"Recorded Session Cost: ${session_cost:.6f}")

        except errors.APIError as error:

            print("API Error:", error.code)


except KeyboardInterrupt:

    print("\nConversation interrupted.")


finally:

    client.close()

    print("\n--- Final Session Report ---")

    print("Total Turns:", turn_count)

    print("Recorded Total Tokens:", total_tokens)

    print("Requests Without Usage:", missing_usage_count)
