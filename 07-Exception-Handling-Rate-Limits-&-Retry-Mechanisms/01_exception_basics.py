
# ============================================================
# STEP 1: Start the application
# ============================================================

print("=== Python Exception Handling ===")


# ============================================================
# STEP 2: Execute potentially unsafe operations
# ============================================================

try:

    # Convert user input into integers.
    number1 = int(input("Enter first number: "))

    number2 = int(input("Enter second number: "))

    # This operation may raise ZeroDivisionError.
    result = number1 / number2


# ============================================================
# STEP 3: Handle invalid input
# ============================================================

except ValueError:

    print("Please enter valid integers.")


# ============================================================
# STEP 4: Handle division by zero
# ============================================================

except ZeroDivisionError:

    print("Cannot divide a number by zero.")


# ============================================================
# STEP 5: Execute when no exception occurs
# ============================================================

else:

    print("Result:", result)


# ============================================================
# STEP 6: Execute regardless of handled failure or success
# ============================================================

finally:

    print("Operation completed.")
