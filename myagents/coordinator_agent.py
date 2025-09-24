import requests
from agents import Agent, Runner, RunConfig, set_tracing_disabled
from my_config.gemini_config import MODEL
from myagents.agriculture_agent import Agriculture_Agent
from myagents.finance_agent import Finance_Agent
from myagents.health_and_air_agent import Health_and_Air_Quality_Agent
from myagents.ingest_agent import Ingest_Agent
from myagents.media_verification_agent import Media_Verification_Agent
from myagents.rescue_and_routing_agent import Rescue_and_Routing_Agent

set_tracing_disabled(True)

Coordinator_Agent = Agent(
    name="Coordinator_Agent",
    instructions="Coordinate and delegate tasks to specialized agents based on query. For weather queries, use Agriculture_Agent or Health_and_Air_Quality_Agent. For disaster queries, use Ingest_Agent or Media_Verification_Agent. For routing queries, use Rescue_and_Routing_Agent. For cost queries, use Finance_Agent. Summarize responses clearly.",
    handoffs=[
        Agriculture_Agent,
        Ingest_Agent,
        Health_and_Air_Quality_Agent,
        Rescue_and_Routing_Agent,
        Finance_Agent,
        Media_Verification_Agent
    ],
    model=MODEL
)