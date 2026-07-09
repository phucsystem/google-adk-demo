# Brainstorm — Google ADK Sample Demo with DeepSeek

- **Date**: 2026-07-09
- **Topic**: Set up sample Google ADK demo using a DeepSeek model
- **Modes**: none (no --html/--wiki)
- **Status**: design approved

## Problem Statement

Need a minimal, runnable sample proving Google ADK (Python) can drive a **DeepSeek** model. ADK is Gemini-native; DeepSeek plugs in through the LiteLLM wrapper. Goal is a clean reference scaffold, not a product.

## Confirmed Requirements

| Item | Decision |
|------|----------|
| Expected output | Runnable ADK project: 1 DeepSeek agent + 1 custom tool, launchable via `adk web` and `adk run` |
| Acceptance | `uv run adk run deepseek_agent` → chat works; tool-triggering question returns tool-informed answer; `uv run adk web` serves same agent with trace inspector |
| Out of scope | multi-agent, MCP, memory/session persistence, deployment, evals |
| Constraints | uv project; `deepseek-chat` (V3) via LiteLLM; key from gitignored `.env` |
| Touchpoints | all new files (greenfield, empty dir, not a git repo) |

## Codebase Context (scout)

- Empty greenfield dir; not a git repo.
- Python 3.11.11 + uv 0.8.14 present; `google-adk` not installed.
- `GEMINI_API_KEY` set; **no `DEEPSEEK_API_KEY`** — must be supplied via `.env`.
- ADK convention: `agent_dir/{__init__.py, agent.py}` with `root_agent = Agent(...)`.

## Evaluated Approaches

1. **Single agent + 1 mock tool (CHOSEN)** — KISS. One `get_weather(city)` returning canned data (no external API to sign up for). Proves ADK↔DeepSeek wiring + tool-calling in ~6 files.
2. Bare chat agent (no tools) — rejected: doesn't demonstrate ADK's tool loop, the interesting part.
3. Multi-agent / MCP — rejected: over-engineered for a sample; DeepSeek tool-calling reliability degrades with complexity.

## Recommended Solution

```
google-adk-demo/
├── pyproject.toml            # google-adk, litellm, python-dotenv
├── .env.example              # DEEPSEEK_API_KEY= (committed template)
├── .env                      # real key (gitignored)
├── .gitignore
├── README.md                 # setup + run
└── deepseek_agent/
    ├── __init__.py           # from . import agent
    └── agent.py              # root_agent = Agent(model=LiteLlm("deepseek/deepseek-chat"), tools=[get_weather])
```

Agent core:
```python
from google.adk import Agent
from google.adk.models.lite_llm import LiteLlm

root_agent = Agent(
    name="deepseek_assistant",
    model=LiteLlm(model="deepseek/deepseek-chat"),
    instruction="You are a helpful assistant. Use tools when relevant.",
    description="DeepSeek-backed sample agent.",
    tools=[get_weather],
)
```

## Implementation Considerations & Risks

- **Env loading**: `DEEPSEEK_API_KEY` must be in process env for LiteLLM. ADK auto-loads `.env` beside the agent package; add explicit `load_dotenv()` in `agent.py` as fallback. Verify during implementation.
- **Version pinning**: ADK ships weekly — pin a known-good minor so the demo doesn't break on an API rename.
- **Tool-calling reliability**: DeepSeek V3 weaker than Gemini; kept to a single simple tool deliberately.
- **`deepseek-reasoner` (R1)**: not used — weaker tool-calling; V3 is the right demo choice.

## Success Metrics / Validation

- `uv sync` installs cleanly.
- `uv run adk run deepseek_agent` → interactive chat; "weather in Tokyo?" invokes `get_weather` and answer reflects canned data.
- `uv run adk web` → agent selectable, chat works, event/trace panel shows the tool call.
- `.env` gitignored; `.env.example` committed.

## Next Steps / Dependencies

- Dependency: user supplies a DeepSeek API key into `.env`.
- Hand off to `/ck:plan` (default mode — new greenfield feature, no existing behavior to lock in via TDD).

## Open Questions

- None blocking. Confirm ADK version to pin during planning (check latest stable at implement time).
