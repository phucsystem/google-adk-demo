from dotenv import load_dotenv
from google.adk import Agent
from google.adk.models.lite_llm import LiteLlm

# LiteLLM reads DEEPSEEK_API_KEY from the process env; load it from .env first.
load_dotenv()

_WEATHER = {
    "tokyo": {"condition": "Rainy", "temp_c": 18},
    "london": {"condition": "Cloudy", "temp_c": 12},
    "san francisco": {"condition": "Foggy", "temp_c": 15},
}


def get_weather(city: str) -> dict:
    """Return the current weather for a city.

    Args:
        city: Name of the city to look up (e.g. "Tokyo").

    Returns:
        A dict with status "ok" plus condition and temp_c, or status "error".
    """
    weather = _WEATHER.get(city.strip().lower())
    if weather is None:
        return {"status": "error", "message": f"No weather data for '{city}'."}
    return {"status": "ok", "city": city, **weather}


root_agent = Agent(
    name="deepseek_assistant",
    model=LiteLlm(model="deepseek/deepseek-chat"),
    description="DeepSeek-backed sample agent with a weather tool.",
    instruction=(
        "You are a helpful assistant. When the user asks about the weather, "
        "call the get_weather tool and answer using its result. "
        "For anything else, respond conversationally. Be concise."
    ),
    tools=[get_weather],
)
