import os
from dotenv import load_dotenv
from tavily import TavilyClient

# Load environment variables
load_dotenv()

# Initialize Tavily Client
client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

def tavily_search(query: str, max_results: int = 5) -> str:
    """
    Real-time internet search karke top results return karta hai.
    Tokens bachane ke liye content ko 300 characters tak limit kiya gaya hai.
    """
    try:
        response = client.search(query=query, max_results=max_results)
        results = []
        
        for item in response.get("results", []):
            snippet = item.get("content", "")
            # Truncating to avoid wall of text for the LLM
            if len(snippet) > 300:
                snippet = snippet[:300] + "..."
                
            results.append(f"Title: {item.get('title')}\nSnippet: {snippet}")
            
        return "\n\n".join(results)
    except Exception as e:
        return f"Search error occurred: {str(e)}"