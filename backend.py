import os
import certifi
from dotenv import load_dotenv
from pathlib import Path
load_dotenv()
from typing import TypedDict,Annotated
import psycopg
from psycopg.rows import dict_row
import uuid
import operator
from langgraph.graph import StateGraph,START,END
from langgraph.checkpoint.postgres import PostgresSaver
from langchain_core.messages import (AnyMessage,HumanMessage,AIMessage,SystemMessage)
from langchain_groq import ChatGroq

from Tools.tavily_agent import Tavily_search
from Tools.flight_agent import search_flight
import uuid
from fastapi import FastAPI, HTTPException
from typing import Optional

os.environ["LANGCHAIN_TRACING_V2"] = "false"
os.environ["LANGSMITH_TRACING"] = "false"

def get_database_url():
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise ValueError("DATABASE_URL environment variable is not set.")

    if "sslmode=" not in database_url:
        separator = "&" if "?" in database_url else "?"
        database_url += f"{separator}sslmode=require"
    return database_url

Groq_api_key = os.getenv("GROQ_API_KEY")
if not Groq_api_key:
    raise ValueError("GROQ_API_KEY is missing. Please add it to your environment variables.")

llm = ChatGroq(model="openai/gpt-oss-120b", api_key=Groq_api_key)

# StateGraph initialization

class TravelState(TypedDict):
    messages: Annotated[list[AnyMessage], operator.add]
    user_query: str
    flight_results: str
    hotel_results: str
    itinerary: str
    llm_calls: int

# Flight Agent function
def flight_agent(state: TravelState):
    user_query = state["user_query"]
    flight_data = search_flight(user_query)
    return {
        "flight_results": flight_data,
        "messages": [
            AIMessage(content=f"Flight results fetched: {flight_data}")
        ],
        "llm_calls": state.get("llm_calls", 0) + 1
    }

# Hotel Agent function
def hotel_agent(state: TravelState):
    user_query = state["user_query"]
    hotel_data = Tavily_search(user_query)
    return {
        "hotel_results": hotel_data,
        "messages": [
            AIMessage(content=f"Hotel results fetched: {hotel_data}")
        ],
        "llm_calls": state.get("llm_calls", 0) + 1
    }


# Itinerary Agent function
def itinerary_agent(state: TravelState):
    prompt = f"""
Create a complete travel itinerary based on the following flight and hotel results.

User Query: {state['user_query']}
Flight Results: {state['flight_results']}
Hotel Results: {state['hotel_results']}

Make the itinerary practical, safe, budget-aware, and easy to follow.
"""
    response = llm.invoke([
        SystemMessage(content="You are an expert travel planner."),
        HumanMessage(content=prompt)
    ])

    return {
        "itinerary": response.content,
        "messages": [response],
        "llm_calls": state.get("llm_calls", 0) + 1
    }



# Final Agent function
def final_agent(state: TravelState):

    prompt = f"""
You are a professional AI travel assistant.

Prepare a final travel response using the information below.

USER QUERY:
{state['user_query']}

FLIGHT RESULTS:
{state['flight_results']}

HOTEL RESULTS:
{state['hotel_results']}

TRAVEL ITINERARY:
{state['itinerary']}

Instructions:

1. Present flight details clearly.
2. Present hotel recommendations with available details.
3. Provide a brief overview of the suggested hotel.
4. Hotel suggestion.
5. Day-Day itinerary
6. Include the complete travel itinerary.
7. Mention prices only if provided in the results.
8. Do not invent flight schedules, hotel prices, availability, or booking confirmations.
9. If information is missing, clearly mention it.
10. Use headings, bullet points, and readable formatting.
11. Give practical travel tips at the end.

STRICT RULES:

1. Never invent flight numbers, ticket prices,
   hotel names, booking availability or dates.

2. Use only information supplied by the tools.

3. Clearly distinguish verified data from estimates.

4. Never assume departure city, travellers,
   duration or travel dates.

5. Stay within the user's total budget.

6. If required information is missing,
   ask the user for clarification.

7. Do not claim a flight or hotel is bookable
   unless booking availability has been verified.

8. Never create a return flight by copying
   an outbound flight.

Create a clear and user-friendly final travel response.
"""

    response = llm.invoke([
        SystemMessage(
            content="You are an expert AI travel assistant. "
                    "Your job is to prepare the final travel response."
        ),
        HumanMessage(content=prompt)
    ])

    return {
        "messages": [response],
        "llm_calls": state.get("llm_calls", 0) + 1
    }

# Build the StateGraph

graph =StateGraph(TravelState)

graph.add_node("flight", flight_agent)
graph.add_node("hotel", hotel_agent)
graph.add_node("itinerary", itinerary_agent)
graph.add_node("final", final_agent)

# build the edges of the graph connection

graph.add_edge(START,"flight")
graph.add_edge("flight", "hotel")
graph.add_edge("hotel", "itinerary")
graph.add_edge("itinerary", "final")
graph.add_edge("final", END)

# Database connection and PostgresSaver initialization

database_url = get_database_url()

_conn = psycopg.connect(database_url, row_factory=dict_row, autocommit=True)
checkpointer = PostgresSaver(_conn)
checkpointer.setup()

travel_graph = graph.compile(checkpointer=checkpointer)


# fastapi functions to handle requests

app = FastAPI()


@app.post("/run-travel-agent")
def run_travel_agent(userinput: str, thread: Optional[str] = None):

    try:
        # 1. Generate unique thread ID if not provided
        if not thread:
            thread = str(uuid.uuid4())

        # 2. Prepare configuration
        config = {
            "configurable": {
                "thread_id": thread
            }
        }

        # 3. Prepare initial state
        initial_state = {
            "user_query": userinput,
            "messages": [
                HumanMessage(content=userinput)
            ],
            "flight_results": "",
            "hotel_results": "",
            "itinerary": "",
            "llm_calls": 0
        }

        # 4. Invoke travel graph
        result = travel_graph.invoke(
            initial_state,
            config=config
        )

        # 5. Return final response
        return {
            "success": True,
            "thread_id": thread,
            "flight_results": result.get("flight_results", ""),
            "hotel_results": result.get("hotel_results", ""),
            "itinerary": result.get("itinerary", ""),
            "response": result["messages"][-1].content,
            "llm_calls": result["llm_calls"]
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )