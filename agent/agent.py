from strands import Agent
from strands.models.openai import OpenAIModel

from .prompts import SYSTEM_PROMPT_ADV
from .tools import search_knowledge_base_tool, check_station_status, analyze_satellite_image


def create_agent() -> Agent:
    model = OpenAIModel(model_id="gpt-5-mini")
    return Agent(
        model=model,
        system_prompt=SYSTEM_PROMPT_ADV,
        tools=[search_knowledge_base_tool, check_station_status, analyze_satellite_image],
    )
