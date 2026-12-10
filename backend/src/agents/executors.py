"""The two ReAct executors; they only get the MCP tools they need."""
from langchain.agents import create_agent

from src.agents.prompts import DESTINATION_PROMPT, LOGISTICS_PROMPT
from src.llm import reasoning_llm


def build_executors(tools: dict):
    destination = create_agent(model=reasoning_llm(), tools=[tools["search_destination_info"]],
                               name="destination_research_agent", system_prompt=DESTINATION_PROMPT)
    logistics = create_agent(model=reasoning_llm(),
                             tools=[tools["calculate_trip_budget"], tools["get_travel_requirements"]],
                             name="trip_logistic_agent", system_prompt=LOGISTICS_PROMPT)
    return destination, logistics
