"""Weather tools. Demonstrates real-time data plus ADK session-state memory."""

import requests
from google.adk.tools.tool_context import ToolContext

# Open-Meteo is free and needs no API key. Geocode the city, then read current weather.
_GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
_FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

# Key under which the last successful lookup is remembered in session state.
_LAST_WEATHER_KEY = "last_weather"

# WMO weather interpretation codes -> human-readable condition.
_WMO_CONDITIONS = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snowfall",
    73: "Moderate snowfall",
    75: "Heavy snowfall",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


def get_weather(city: str, tool_context: ToolContext) -> dict:
    """Get the current real-time weather for a city.

    Uses the free Open-Meteo API (no key required): geocodes the city name,
    then fetches current conditions. The result is remembered in session
    state so it can be recalled later.

    Args:
        city: Name of the city to look up (e.g. "Tokyo").

    Returns:
        On success: {"status": "ok", "city", "country", "condition",
        "temp_c", "wind_kph"}. On failure: {"status": "error", "message"}.
    """
    try:
        geo = requests.get(
            _GEOCODE_URL,
            params={"name": city, "count": 1, "language": "en", "format": "json"},
            timeout=10,
        )
        geo.raise_for_status()
        results = geo.json().get("results")
        if not results:
            return {"status": "error", "message": f"No location found for '{city}'."}
        place = results[0]

        forecast = requests.get(
            _FORECAST_URL,
            params={
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "current": "temperature_2m,weather_code,wind_speed_10m",
                "wind_speed_unit": "kmh",
            },
            timeout=10,
        )
        forecast.raise_for_status()
        current = forecast.json()["current"]

        result = {
            "status": "ok",
            "city": place.get("name", city),
            "country": place.get("country", ""),
            "condition": _WMO_CONDITIONS.get(current["weather_code"], "Unknown"),
            "temp_c": current["temperature_2m"],
            "wind_kph": current["wind_speed_10m"],
        }
        tool_context.state[_LAST_WEATHER_KEY] = result
        return result
    except requests.RequestException as exc:
        return {"status": "error", "message": f"Weather lookup failed: {exc}"}


def recall_last_weather(tool_context: ToolContext) -> dict:
    """Recall the most recent weather lookup from this session's memory.

    Returns:
        The last get_weather result, or {"status": "error"} if none yet.
    """
    last = tool_context.state.get(_LAST_WEATHER_KEY)
    if last is None:
        return {"status": "error", "message": "No weather has been looked up yet."}
    return last
