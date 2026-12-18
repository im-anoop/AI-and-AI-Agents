
from agent import ask_agent

# Test 1: Weather tool
print("\n========== WEATHER AGENT TEST ==========")

ask_agent("What is the current weather in Mumbai?")


# Test 2: Calculator tool
print("\n========== CALCULATOR AGENT TEST ==========")

ask_agent("Calculate 450 multiplied by 25.")


# Test 3: Direct response without a tool
print("\n========== DIRECT RESPONSE TEST ==========")

ask_agent("What is an AI agent? Explain in two sentences.")
