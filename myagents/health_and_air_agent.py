import requests
import os
from agents import Agent, function_tool
from pydantic import BaseModel, ValidationError, Field
from typing import Dict
from pydantic import field_validator
from my_config.gemini_config import MODEL

class HealthAirInput(BaseModel):
    location: str = Field(..., min_length=1)

    @field_validator("location")
    def strip_location(cls, v):
        return v.strip()

@function_tool
def get_weatherapi_air_quality(location: str = "Pakistan") -> dict:
    try:
        input_data = HealthAirInput(location=location)
        api_key = os.getenv("WEATHERAPI_KEY")
        if not api_key:
            return {"error": "WEATHERAPI_KEY not found"}
        url = f"https://api.weatherapi.com/v1/current.json?key={api_key}&q={input_data.location}&aqi=yes"
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except ValidationError as e:
        return {"error": str(e)}
    except requests.RequestException as e:
        return {"error": str(e)}

@function_tool
def get_openweather_air_quality(location: str = "Pakistan") -> dict:
    try:
        input_data = HealthAirInput(location=location)
        api_key = os.getenv("OPENWEATHER_API_KEY")
        if not api_key:
            return {"error": "OPENWEATHER_API_KEY not found"}
        geocode_url = f"http://api.openweathermap.org/geo/1.0/direct?q={input_data.location}&limit=1&appid={api_key}"
        geocode_response = requests.get(geocode_url)
        geocode_response.raise_for_status()
        geocode_data = geocode_response.json()
        if not geocode_data or "lat" not in geocode_data[0]:
            return {"error": f"Could not geocode {input_data.location}"}
        lat, lon = geocode_data[0]["lat"], geocode_data[0]["lon"]
        air_quality_url = f"http://api.openweathermap.org/data/2.5/air_pollution?lat={lat}&lon={lon}&appid={api_key}"
        response = requests.get(air_quality_url)
        response.raise_for_status()
        return response.json()
    except ValidationError as e:
        return {"error": str(e)}
    except requests.RequestException as e:
        return {"error": str(e)}

Health_and_Air_Quality_Agent = Agent(
    name="Health_and_Air_Quality_Agent",
    instructions="Use tools to fetch raw air quality and health data. Do not modify data.",
    tools=[get_weatherapi_air_quality, get_openweather_air_quality],
    model=MODEL
)