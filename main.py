import os
from dotenv import load_dotenv
import asyncio
from fastapi import FastAPI, Request
from pydantic import BaseModel
from agents import Runner, RunConfig, set_tracing_disabled
from my_config.gemini_config import MODEL
from myagents.coordinator_agent import Coordinator_Agent
import uvicorn
import logging
from fastapi.middleware.cors import CORSMiddleware

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables with explicit path
load_dotenv("E:/startup/omniman/backend1/.env")
logger.info(f"GEMINI_API_KEY loaded: {os.getenv('GEMINI_API_KEY')}")

app = FastAPI()

# Update CORS middleware with detailed logging
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3000/dashboard"],  # Ensure both origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Explicit OPTIONS handler for debugging
@app.options("/api/messages")
async def options_endpoint(request: Request):
    logger.info(f"OPTIONS request received: {request.headers}")
    return {"message": "CORS preflight handled"}

class Message(BaseModel):
    content: str

class CoordinatorInput(BaseModel):
    query: str

def correct_query(query: str) -> str:
    from difflib import get_close_matches
    keywords = {
        "weather": ["weather", "temperature", "forecast", "climate"],
        "routing": ["route", "routing", "path", "shelter"],
        "cost": ["cost", "logistics", "expense"],
        "disaster": ["disaster", "hazard", "flood", "risk"]
    }
    words = query.lower().split()
    corrected = []
    for word in words:
        for cat, options in keywords.items():
            if any(w in word for w in options):
                matches = get_close_matches(word, options, n=1, cutoff=0.8)
                corrected.append(matches[0] if matches else word)
                break
        else:
            corrected.append(word)
    return " ".join(corrected)

@app.post("/api/messages")
async def chat_endpoint(message: Message):
    set_tracing_disabled(True)
    validated_input = CoordinatorInput(query=message.content)
    corrected_query = correct_query(validated_input.query)
    run_config = RunConfig(model=MODEL, tracing_disabled=True)
    try:
        result = await Runner.run(starting_agent=Coordinator_Agent, input=corrected_query, run_config=run_config)
        return {"response": result.final_output if hasattr(result, "final_output") else "No response"}
    except Exception as e:
        logger.error(f"Runner error: {str(e)}")
        return {"response": f"Error: {str(e)}"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)