from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import Optional
from backend import run_json_travel_agent, run_travel_agent
import json
from tavily import TavilyClient
import os
from dotenv import load_dotenv

app = FastAPI(
    title="TripMate AI",
    description="Multi-Agent Travel Planner using LangGraph, Groq & FastAPI"
)
# Load environment variables
load_dotenv()

# Initialize Tavily Client
client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

# Static and Template mounts
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Request Pydantic Schema
class TravelRequest(BaseModel):
    message: str
    thread_id: Optional[str] = None

@app.get("/")
async def read_root(request: Request):
    """HTML Homepage render karega"""
    return templates.TemplateResponse(request, "index.html")

@app.post("/api/travel")
async def travel_planner(request: TravelRequest):
    """Main API route jo agent graph ko trigger karega"""
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")
    
    try:
        response = run_travel_agent(
            user_input=request.message, 
            thread_id=request.thread_id
        )
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


    import json

@app.post("/api/json/travel")
async def travel_planner(request: TravelRequest):
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")
    
    try:
        response = run_json_travel_agent(
            user_input=request.message, 
            thread_id=request.thread_id
        )
        
        # Stringified JSON ko actual JSON object mein parse karein
        parsed_final_response = json.loads(response["final_response"])
        destination = parsed_final_response.get("destination_keyword", "Travel Destination")
        # 3. Tavily se us destination ki HD Image fetch karein
        image_url = "https://via.placeholder.com/800x400?text=Image+Not+Found" # Default
        try:
            # Tavily ka image search feature
            img_search = client.search(
                f"{destination} beautiful landmark HD", 
                include_images=True, 
                max_results=1
            )
            if img_search.get("images"):
                image_url = img_search["images"][0] # Pehli image ka URL utha lein
        except Exception as img_err:
            print(f"Image search failed: {img_err}")
        
        # 4. Image URL ko final JSON mein inject karein
        parsed_final_response["hero_image_url"] = image_url
        return {
            "status": "success",
            "data": parsed_final_response,
            "thread_id": response["thread_id"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "message": "TripMate AI backend is running smoothly"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)