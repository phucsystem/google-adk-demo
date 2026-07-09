from dotenv import load_dotenv
from google.adk import Agent
from google.adk.models.lite_llm import LiteLlm

from .config import AGENT_DESCRIPTION, AGENT_NAME, MODEL
from .prompt import ROOT_AGENT_INSTRUCTION
from .tools import get_weather, recall_last_weather

# LiteLLM reads DEEPSEEK_API_KEY from the process env; load it from .env first.
load_dotenv()

root_agent = Agent(
    name=AGENT_NAME,
    model=LiteLlm(model=MODEL),
    description=AGENT_DESCRIPTION,
    instruction=ROOT_AGENT_INSTRUCTION,
    tools=[get_weather, recall_last_weather],
)
