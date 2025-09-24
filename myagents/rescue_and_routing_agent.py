import requests
import os
from agents import Agent, function_tool
from pydantic import BaseModel, ValidationError, Field
from typing import Dict
from pydantic import field_validator
from my_config.gemini_config import MODEL

class RoutingInput(BaseModel):
    location: str = Field(..., min_length=1)
    start: str = Field(..., min_length=1)
    end: str = Field(..., min_length=1)

    @field_validator("location", "start", "end")
    def strip_strings(cls, v):
        return v.strip()

@function_tool
def get_openweather_data(location: str = "Pakistan") -> dict:
    try:
        input_data = RoutingInput(location=location, start="dummy", end="dummy")
        api_key = os.getenv("OPENWEATHER_API_KEY")
        if not api_key:
            return {"error": "OPENWEATHER_API_KEY not found"}
        url = f"https://api.openweathermap.org/data/2.5/weather?q={input_data.location}&appid={api_key}"
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except ValidationError as e:
        return {"error": str(e)}
    except requests.RequestException as e:
        return {"error": str(e)}

@function_tool
def get_openrouteservice_data(start: str = "31.5204,74.3587", end: str = "33.6844,73.0479") -> dict:
    try:
        input_data = RoutingInput(location="dummy", start=start, end=end)
        api_key = os.getenv("OPENROUTESERVICE_API_KEY")
        if not api_key:
            return {"error": "OPENROUTESERVICE_API_KEY not found"}
        url = f"https://api.openrouteservice.org/v2/directions/driving-car?api_key={api_key}&start={input_data.start}&end={input_data.end}"
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except ValidationError as e:
        return {"error": str(e)}
    except requests.RequestException as e:
        return {"error": str(e)}

Rescue_and_Routing_Agent = Agent(
    name="Rescue_and_Routing_Agent",
    instructions="Use tools to fetch raw route and shelter data. Do not modify data.",
    tools=[get_openweather_data, get_openrouteservice_data],
    model=MODEL
)