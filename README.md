# Google ADK + DeepSeek Sample

Minimal [Google ADK](https://google.github.io/adk-docs/) (Python) agent driven by a **DeepSeek** model via the LiteLLM wrapper. One agent, a real-time weather tool, and a session-memory recall tool — runnable from the terminal or a browser.

## Prerequisites

- [uv](https://docs.astral.sh/uv/) (Python 3.11+)
- A DeepSeek API key — https://platform.deepseek.com/

## Setup

```bash
cp .env.example .env      # then paste your key into DEEPSEEK_API_KEY
uv sync
```

## Run

Terminal chat:

```bash
uv run adk run deepseek_agent
```

Browser dev UI (chat + event/trace inspector) on port 3000:

```bash
uv run adk web --port 3000
```

Then open http://localhost:3000 and select `deepseek_assistant`.

> If port 3000 is taken (e.g. a running Node/Vite dev server, or macOS AirPlay on 5000), pass any free port with `--port`.

## Try it

Ask *"What's the weather in Tokyo?"* — the agent calls `get_weather`, which fetches **real-time** conditions, and answers from that data. Any city works. Then ask *"and how windy was that again?"* — it calls `recall_last_weather`, answering from session memory without a second lookup. Non-weather questions are answered conversationally with no tool call.

## Layout

```
deepseek_agent/
├── __init__.py     # exposes the agent package to ADK
├── agent.py        # assembles root_agent from the pieces below
├── config.py       # model id + agent name/description
├── prompt.py       # the agent's instruction text
└── tools/
    ├── __init__.py
    └── weather.py  # get_weather (real-time) + recall_last_weather (memory)
```

This mirrors the standard ADK sample layout: **prompt**, **config**, and **tools** each live in their own module, and `agent.py` just wires them together.

### Where "memory" lives in ADK

ADK has two memory concepts, and neither is a folder:

- **Session state** (short-term, per-conversation): a dict at `tool_context.state`. `get_weather` writes its result there; `recall_last_weather` reads it back. This is the memory demonstrated here and it works out of the box with `adk run` / `adk web`.
- **Memory service** (long-term, cross-session): a service passed to a `Runner` (`InMemoryMemoryService`, `VertexAiMemoryBankService`, …). `adk run` / `adk web` supply an in-memory one automatically; wire your own only when running via a custom `Runner`.

## Development

Guidelines for extending this agent. Keep the module split — `agent.py` only wires pieces together; behavior lives in `config.py`, `prompt.py`, and `tools/`.

### Add a tool

1. Write a plain function in a module under `deepseek_agent/tools/` (or add to `weather.py`). Give it a type-hinted signature and a docstring with `Args:`/`Returns:` — ADK derives the model-facing schema from these, so they must be accurate.
2. To read/write per-conversation memory, add a `tool_context: ToolContext` parameter (last). ADK injects it at runtime and hides it from the model's schema.
3. Export it from `tools/__init__.py`.
4. Add it to the `tools=[...]` list in `agent.py`.
5. If the model should know when to call it, mention it in `prompt.py`.

Example — schema excludes `tool_context`, exposes only `city`:

```python
def get_weather(city: str, tool_context: ToolContext) -> dict:
    """Get the current weather for a city.

    Args:
        city: Name of the city (e.g. "Tokyo").
    Returns:
        {"status": "ok", ...} or {"status": "error", "message": ...}.
    """
```

### Change the model or prompt

- **Model**: edit `MODEL` in `config.py`. Any [LiteLLM-supported](https://docs.litellm.ai/docs/providers) provider works (`deepseek/deepseek-reasoner`, `gemini/gemini-2.5-flash`, `openai/gpt-4o`, …) — set that provider's API key in `.env`.
- **Behavior/persona**: edit `ROOT_AGENT_INSTRUCTION` in `prompt.py`. Keep tool-calling guidance explicit; DeepSeek follows named-tool instructions better than implicit hints.

### Conventions

- Python: `snake_case`, 4-space indent, type hints on tool signatures.
- Tools return a `dict` with a `"status"` field (`"ok"` / `"error"`) so the model can reason about failures.
- Comment only non-obvious *why* (e.g. the `tool_context` schema exclusion); let self-explanatory code speak for itself.
- Never commit `.env`; keep new secrets out of git and add a matching line to `.env.example`.

### Verify a change

No API key needed for structure checks:

```bash
# Imports, tool wiring, and ADK schema generation all resolve:
uv run python -c "from deepseek_agent.agent import root_agent; print([t.__name__ for t in root_agent.tools])"

# The agent is discoverable by adk web / adk run:
uv run adk web --port 3000   # then GET /list-apps returns ["deepseek_agent"]
```

A full conversational test (the DeepSeek round-trip) requires a valid `DEEPSEEK_API_KEY` in `.env`.

## Notes

- The model is `deepseek/deepseek-chat` (DeepSeek V3), routed through `google.adk.models.lite_llm.LiteLlm`. Change it in `deepseek_agent/config.py`.
- Weather is live from the [Open-Meteo](https://open-meteo.com/) API — free, **no API key required** (so DeepSeek's key is the only secret you need).
- DeepSeek's function-calling is less consistent than Gemini's; the demo keeps tools small and single-purpose to stay reliable.
- Swap in `deepseek/deepseek-reasoner` (R1) by editing `MODEL` in `deepseek_agent/config.py`.
