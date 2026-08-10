import os
import requests
from dotenv import load_dotenv

load_dotenv()

AVIATION_API_KEY = os.getenv("AVIATION_API_KEY")
DEFAULT_ORIGIN = os.getenv("DEFAULT_ORIGIN", "DEL")

def search_flights(query: str, limit: int = 5) -> str:
    """
    AviationStack API se real-time flights fetch karta hai.
    """
    # Base URL for AviationStack flight data
    url = "http://api.aviationstack.com/v1/flights"
    
    params = {
        'access_key': AVIATION_API_KEY,
        'limit': limit
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        flights_info = []
        for flight in data.get("data", []):
            airline = flight.get("airline", {}).get("name", "Unknown Airline")
            departure = flight.get("departure", {}).get("airport", "Unknown")
            arrival = flight.get("arrival", {}).get("airport", "Unknown")
            status = flight.get("flight_status", "Unknown")
            flight_num = flight.get("flight", {}).get("iata", "N/A")
            
            # Clean string format for the LLM to understand easily
            flights_info.append(
                f"- Flight {flight_num} ({airline}): {departure} -> {arrival} | Status: {status}"
            )
            
        if not flights_info:
            return "No flights found currently."
            
        return "\n".join(flights_info)
        
    except Exception as e:
        return f"Error fetching flight data: {str(e)}"