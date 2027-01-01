from Tools.tavily_agent import Tavily_search
from Tools.flight_agent import search_flight
from backend import run_travel_agent

# response = Tavily_search("find me the best travel destinations for a summer vacation in Europe")
# print(response)

# response = search_flight("plan a 7 days trip from Mumbai to Italy in 1 january 2027")
# print(response)

userinput = input("Enter your travel request: ")

response = run_travel_agent(userinput =userinput,thread="test_user")

print(f"Final response: {response}")
