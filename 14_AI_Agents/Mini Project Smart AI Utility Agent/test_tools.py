
from tools import get_weather, calculate


print("\n========== WEATHER TEST ==========")

weather_result = get_weather("Mumbai")

print(weather_result)


print("\n========== CALCULATOR TEST ==========")

calculation_result = calculate(
    a=450,
    b=25,
    operation="multiply"
)

print(calculation_result)


print("\n========== ERROR HANDLING TEST ==========")

error_result = calculate(
    a=100,
    b=0,
    operation="divide"
)

print(error_result)
