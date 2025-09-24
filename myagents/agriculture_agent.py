import requests
from agents import Agent, function_tool
from pydantic import BaseModel, ValidationError, Field
from typing import Dict
from pydantic import field_validator
from my_config.gemini_config import MODEL
import os

class WeatherInput(BaseModel):
    location: str = Field(..., min_length=1)

    @field_validator("location")
    @classmethod
    def strip_location(cls, v: str) -> str:
        return v.strip()

@function_tool
def get_openweather_data(location: str = "Pakistan") -> dict:
    try:
        input_data = WeatherInput(location=location)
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
def get_weatherapi_data(location: str = "Pakistan") -> dict:
    try:
        input_data = WeatherInput(location=location)
        api_key = os.getenv("WEATHERAPI_KEY")
        if not api_key:
            return {"error": "WEATHERAPI_KEY not found"}
        url = f"https://api.weatherapi.com/v1/current.json?key={api_key}&q={input_data.location}"
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except ValidationError as e:
        return {"error": str(e)}
    except requests.RequestException as e:
        return {"error": str(e)}

Agriculture_Agent = Agent(
    name="Agriculture_Agent",
    instructions="Use tools to fetch raw weather data. Do not modify data.",
    tools=[get_openweather_data, get_weatherapi_data],
    model=MODEL
)