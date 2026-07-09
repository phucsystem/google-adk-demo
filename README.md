# Google ADK + DeepSeek Sample

Minimal [Google ADK](https://google.github.io/adk-docs/) (Python) agent driven by a **DeepSeek** model via the LiteLLM wrapper. One agent, one tool, runnable from the terminal or a browser.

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

## Notes

- The model is `deepseek/deepseek-chat` (DeepSeek V3), routed through `google.adk.models.lite_llm.LiteLlm`. Change it in `deepseek_agent/config.py`.
- Weather is live from the [Open-Meteo](https://open-meteo.com/) API — free, **no API key required** (so DeepSeek's key is the only secret you need).
- DeepSeek's function-calling is less consistent than Gemini's; the demo uses a single simple tool to keep it reliable.
- Swap in `deepseek/deepseek-reasoner` (R1) by editing `MODEL` in `deepseek_agent/config.py`.
