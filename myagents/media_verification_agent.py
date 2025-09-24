import requests
import os
from agents import Agent, function_tool
from pydantic import BaseModel, ValidationError, Field
from typing import Dict
from pydantic import field_validator
from my_config.gemini_config import MODEL

class MediaInput(BaseModel):
    query: str = Field(..., min_length=1)
    dataset: str = Field(..., min_length=1)

    @field_validator("query", "dataset")
    def strip_strings(cls, v):
        return v.strip()

@function_tool
def get_reliefweb_data(query: str = "Pakistan media verification") -> dict:
    try:
        input_data = MediaInput(query=query, dataset="dummy")
        api_key = os.getenv("RELIEFWEB_API_KEY")
        if not api_key:
            return {"error": "RELIEFWEB_API_KEY not found"}
        url = f"https://api.reliefweb.int/v1/reports?appname=apidoc&query[value]={input_data.query}"
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except ValidationError as e:
        return {"error": str(e)}
    except requests.RequestException as e:
        return {"error": str(e)}

@function_tool
def get_hdx_data(dataset: str = "pakistan-humanitarian-response") -> dict:
    try:
        input_data = MediaInput(query="dummy", dataset=dataset)
        api_key = os.getenv("HDX_API_KEY")
        if not api_key:
            return {"error": "HDX_API_KEY not found"}
        url = f"https://data.humdata.org/api/3/action/package_show?id={input_data.dataset}"
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except ValidationError as e:
        return {"error": str(e)}
    except requests.RequestException as e:
        return {"error": str(e)}

Media_Verification_Agent = Agent(
    name="Media_Verification_Agent",
    instructions="Use tools to fetch raw media verification data. Do not modify data.",
    tools=[get_reliefweb_data, get_hdx_data],
    model=MODEL
)