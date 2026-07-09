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

Browser dev UI (chat + event/trace inspector):

```bash
uv run adk web
```

Then open the printed URL and select `deepseek_assistant`.

## Try it

Ask *"What's the weather in Tokyo?"* — the agent calls the `get_weather` tool and answers from its (mock) data. Cities with canned data: Tokyo, London, San Francisco. Any other question is answered conversationally with no tool call.

## Layout

```
deepseek_agent/
├── __init__.py   # exposes the agent package to ADK
└── agent.py      # get_weather tool + root_agent (deepseek/deepseek-chat)
```

## Notes

- The model is `deepseek/deepseek-chat` (DeepSeek V3), routed through `google.adk.models.lite_llm.LiteLlm`.
- DeepSeek's function-calling is less consistent than Gemini's; the demo uses a single simple tool to keep it reliable.
- Swap in `deepseek/deepseek-reasoner` (R1) by editing the `model=` line in `deepseek_agent/agent.py`.
