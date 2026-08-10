import os
import operator
import psycopg
from psycopg.rows import dict_row
from typing import TypedDict, Annotated
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.postgres import PostgresSaver

# Import Custom Tools
from tools.flight_tools import search_flights
from tools.tavily_tool import tavily_search
import json
load_dotenv()

# Database URL
DB_URI = os.getenv("DATABASE_URL")

if not DB_URI:
    raise ValueError("DATABASE_URL is missing in .env file.")

# Groq LLM Initialize
llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model_name="llama-3.3-70b-versatile",
    temperature=0.3
)

# State Definition
class TravelState(TypedDict):
    user_query: str
    flight_results: str
    hotel_results: str
    itinerary: str
    final_response: str
    messages: Annotated[list, operator.add]
    llm_calls: int

# --- AGENTS ---
def flight_agent(state: TravelState):
    query = state["user_query"]
    print("✈️ Fetching Flights...")
    flight_data = search_flights(query=query, limit=3)
    return {"flight_results": flight_data, "llm_calls": state.get("llm_calls", 0)}

def hotel_agent(state: TravelState):
    query = state["user_query"]
    print("🏨 Fetching Hotels...")
    hotel_query = f"Best hotels for {query}"
    hotel_data = tavily_search(query=hotel_query, max_results=3)
    return {"hotel_results": hotel_data, "llm_calls": state.get("llm_calls", 0)}

def itinerary_agent(state: TravelState):
    print("🗺️ Planning Itinerary...")
    prompt = f"""
    Create a practical day-by-day travel itinerary based on this request: {state['user_query']}
    Use Flight Info: {state['flight_results']}
    Use Hotel Info: {state['hotel_results']}
    """
    response = llm.invoke([
        SystemMessage(content="You are an expert travel planner."),
        HumanMessage(content=prompt)
    ])
    return {"itinerary": response.content, "llm_calls": state.get("llm_calls", 0) + 1}

def final_response_agent(state: TravelState):
    print("📝 Generating Final Report...")
    prompt = f"""
    Format a final travel plan for: {state['user_query']}
    Include:
    1. Trip Summary
    2. Flight Information: {state['flight_results']}
    3. Hotel Suggestions: {state['hotel_results']}
    4. Day-by-Day Itinerary: {state['itinerary']}
    5. Estimated Budget & Recommendations
    """
    response = llm.invoke([
        SystemMessage(content="You are a professional AI travel assistant. Output in clean Markdown."),
        HumanMessage(content=prompt)
    ])
    return {"final_response": response.content, "llm_calls": state.get("llm_calls", 0) + 1}


# --- WORKFLOW GRAPH ---
workflow = StateGraph(TravelState)

workflow.add_node("flight_agent", flight_agent)
workflow.add_node("hotel_agent", hotel_agent)
workflow.add_node("itinerary_agent", itinerary_agent)
workflow.add_node("final_response_agent", final_response_agent)

workflow.add_edge(START, "flight_agent")
workflow.add_edge("flight_agent", "hotel_agent")
workflow.add_edge("hotel_agent", "itinerary_agent")
workflow.add_edge("itinerary_agent", "final_response_agent")
workflow.add_edge("final_response_agent", END)



# --- POSTGRES RUNNER FUNCTION ---
def run_travel_agent(user_input: str, thread_id: str = None):
    import uuid
    if not thread_id:
        thread_id = str(uuid.uuid4())

    config = {"configurable": {"thread_id": thread_id}}

    # Local Postgres ke through Checkpointer setup
    with psycopg.connect(DB_URI, autocommit=True, row_factory=dict_row) as conn:
        checkpointer = PostgresSaver(conn)
        checkpointer.setup()  # Database mein automatically required tables create kar dega

    
        travel_graph = workflow.compile(checkpointer=checkpointer)
        initial_state = {
            "user_query": user_input,
            "flight_results": "",
            "hotel_results": "",
            "itinerary": "",
            "final_response": "",
            "messages": [],
            "llm_calls": 0
        }

        print(f"🚀 Running LangGraph Workflow (Local Postgres) for Thread: {thread_id}")

        result = travel_graph.invoke(initial_state, config=config)

        return {
            "final_response": result["final_response"],
            "thread_id": thread_id
        }

def final_json_response_agent(state: TravelState):
    print("📝 Generating Final Structured JSON Report...")
    
    prompt = f"""
    Analyze the following travel data and generate a JSON response for a mobile app.
    
    User Query: {state['user_query']}
    Flight Info: {state['flight_results']}
    Hotel Info: {state['hotel_results']}
    Itinerary: {state['itinerary']}
    
    Return ONLY a valid JSON object matching EXACTLY this structure:
    {{
      "trip_title": "5 Days in Dubai",
      "destination_keyword": "Dubai",
      "summary": {{
        "overview": "Brief overview here...",
        "estimated_budget": "₹10000",
        "duration": "5 Days",
        "best_time_to_visit": "Nov to Mar"
      }},
      "flights": {{
        "airline": "Emirates / IndiGo",
        "route": "DEL - DXB",
        "flight_onboard_time": "10:30 AM - 2:30 PM",
        "flight_type": "Direct / Connecting",
        "flight_duration": "4h 15m"
      }},
      "hotels": [
        {{
          "name": "Fortune Hotel Deira",
          "rating": "4.2",
          "price_info": "₹5,000/night"
          "location": "Deira, Dubai",
        }}
      ],
      "itinerary": [
        {{
          "day": "Day 1",
          "title": "Arrival & Dhow Cruise",
          "description": "Check-in at hotel and enjoy evening Creek Dhow Cruise."
        }},
        {{
          "day": "Day 2",
          "title": "Dubai City Tour",
          "description": "Visit Burj Khalifa, Dubai Mall, and Dubai Marina."
        }}
      ]
    }}
    
    Do NOT include any markdown codeblocks or extra text. Output strictly raw JSON.
    """
    
    # Enable JSON mode in Groq
    response = llm.invoke(
        [
            SystemMessage(content="You are an API that outputs strictly JSON."),
            HumanMessage(content=prompt)
        ],
        response_format={"type": "json_object"}  # Forces Groq to return valid JSON
    )
    
    return {
        "final_response": response.content,
        "llm_calls": state.get("llm_calls", 0) + 1
    }

    # --- WORKFLOW GRAPH ---
workflow_json = StateGraph(TravelState)

workflow_json.add_node("flight_agent", flight_agent)
workflow_json.add_node("hotel_agent", hotel_agent)
workflow_json.add_node("itinerary_agent", itinerary_agent)
workflow_json.add_node("final_json_response_agent", final_json_response_agent)

workflow_json.add_edge(START, "flight_agent")
workflow_json.add_edge("flight_agent", "hotel_agent")
workflow_json.add_edge("hotel_agent", "itinerary_agent")
workflow_json.add_edge("itinerary_agent", "final_json_response_agent")
workflow_json.add_edge("final_json_response_agent", END)



# --- POSTGRES RUNNER FUNCTION ---
def run_json_travel_agent(user_input: str, thread_id: str = None):
    import uuid
    if not thread_id:
        thread_id = str(uuid.uuid4())

    config = {"configurable": {"thread_id": thread_id}}

    # Local Postgres ke through Checkpointer setup
    with psycopg.connect(DB_URI, autocommit=True, row_factory=dict_row) as conn:
        checkpointer = PostgresSaver(conn)
        checkpointer.setup()  # Database mein automatically required tables create kar dega

    
        travel_graph = workflow_json.compile(checkpointer=checkpointer)
        initial_state = {
            "user_query": user_input,
            "flight_results": "",
            "hotel_results": "",
            "itinerary": "",
            "final_response": "",
            "messages": [],
            "llm_calls": 0
        }

        print(f"🚀 Running LangGraph Workflow (Local Postgres) for Thread: {thread_id}")

        result = travel_graph.invoke(initial_state, config=config)

        return {
            "final_response": result["final_response"],
            "thread_id": thread_id
        }

    