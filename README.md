# ✈️ TripMate AI - Backend API

Welcome to the backend repository of **TripMate AI**! This is a Multi-Agent Travel Planner powered by AI. It takes a simple travel request from a user and returns a highly detailed, structured JSON travel itinerary—perfect for mobile applications (React Native/iOS/Android).

This project uses **LangGraph** to orchestrate multiple AI agents, **Groq** for lightning-fast LLM reasoning, and **FastAPI** to serve the data seamlessly.

---

## 🌟 Key Features

* **Multi-Agent Architecture:** Uses specialized agents (Flight Agent, Hotel Agent, Itinerary Agent) that talk to each other to build the final plan.
* **Real-time Data Integration:** Fetches real flights via AviationStack and live hotel/activity data via Tavily Search.
* **Smart Memory:** Remembers conversation context and saves checkpoints using PostgreSQL.
* **Mobile-Ready JSON Output:** The final response is strictly formatted in JSON, making it incredibly easy to bind to React Native UI components.
* **Dynamic Hero Images:** Automatically fetches a high-definition image of the destination.

---

## 🛠️ Tech Stack

* **Backend Framework:** FastAPI (Python)
* **AI & Orchestration:** LangChain & LangGraph
* **LLM Provider:** Groq (Llama-3 Model)
* **Database:** PostgreSQL (Local via Homebrew)
* **External APIs:** Tavily (Search) & AviationStack (Flights)

---

## 🚀 Getting Started (Step-by-Step Guide)

Follow these steps to get the backend running on your local machine. This guide assumes you are using a Mac.

### Step 1: Prerequisites
Make sure you have the following installed on your system:
1. **Python 3.9+**
2. **Homebrew** (Package manager for Mac)

### Step 2: Clone the Project & Setup Environment
Open your terminal and run the following commands:

```bash
# 1. Clone the repository (Replace with your actual repo link)
git clone [https://github.com/your-username/tripmate-backend.git](https://github.com/your-username/tripmate-backend.git)
cd tripmate-backend

# 2. Create a virtual environment
python3 -m venv venv

# 3. Activate the virtual environment
source venv/bin/activate

# 4. Install all the required dependencies
pip install -r requirements.txt