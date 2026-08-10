from tools.tavily_tool import tavily_search
from tools.flight_tools import search_flights
from backend import  run_agent

# print("--- Testing Tavily ---")
# print(tavily_search("Best hotels in Tokyo"))

# print("\n--- Testing Flights ---")
# print(search_flights("Flights from DEL"))


if __name__ == "__main__":
    test_query = "Plan a 3 days trip to Dubai from DEL under $1000"
    final_plan = run_agent(test_query)
    print("\n================ FINAL PLAN ================\n")
    print(final_plan)