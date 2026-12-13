
import time
import random


# ============================================================
# STEP 1: Define retry configuration
# ============================================================

MAX_ATTEMPTS = 5

BASE_DELAY = 1

MAX_DELAY = 30


# ============================================================
# STEP 2: Define a custom exception
# ============================================================

class TemporaryAPIError(Exception):

    pass


# ============================================================
# STEP 3: Simulate an unreliable API
# ============================================================

def simulate_api_call(attempt):

    # Simulate failures for the first two attempts.
    if attempt < 3:

        raise TemporaryAPIError(
            "503 Service Unavailable"
        )

    # The third attempt succeeds.
    return "API request completed successfully."


# ============================================================
# STEP 4: Implement retry mechanism
# ============================================================

for attempt in range(1, MAX_ATTEMPTS + 1):

    try:

        print(f"\nAttempt {attempt}/{MAX_ATTEMPTS}")

        result = simulate_api_call(attempt)

        print(result)

        # Exit the loop after a successful request.
        break


    except TemporaryAPIError as error:

        print("Error:", error)

        # Do not retry after the final allowed attempt.
        if attempt == MAX_ATTEMPTS:

            print("Maximum attempts reached.")

            break


        # Calculate exponential backoff.
        delay = min(
            MAX_DELAY,
            BASE_DELAY * (2 ** (attempt - 1))
        )

        # Add full jitter.
        wait_time = random.uniform(0, delay)

        print(
            f"Retrying in {wait_time:.2f} seconds..."
        )

        # Pause execution before the next attempt.
        time.sleep(wait_time)
