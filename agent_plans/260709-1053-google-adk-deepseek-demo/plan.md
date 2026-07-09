---
title: "Google ADK Sample Demo with DeepSeek"
status: pending
created: 2026-07-09
source: brainstorm
brainstorm: ../reports/brainstorm-260709-1053-google-adk-deepseek-demo-report.md
blockedBy: []
blocks: []
---

# Plan: Google ADK Sample Demo with DeepSeek

Minimal runnable Google ADK (Python) sample driving a **DeepSeek** model (`deepseek-chat` / V3) via the LiteLLM wrapper, with one custom tool, runnable through both `adk web` and `adk run`. Greenfield, uv-managed.

## Context

- Brainstorm report: `agent_plans/reports/brainstorm-260709-1053-google-adk-deepseek-demo-report.md`
- Greenfield empty dir; Python 3.11.11 + uv 0.8.14 present; not a git repo.
- ADK latest stable: **2.4.0**; LiteLLM: 1.91.1.
- DeepSeek plugs into ADK via `google.adk.models.lite_llm.LiteLlm("deepseek/deepseek-chat")`, reading `DEEPSEEK_API_KEY`.

## Phases

| Phase | Name | Status | Priority | Depends |
|-------|------|--------|----------|---------|
| 01 | Scaffold Project | pending | P1 | — |
| 02 | Implement Agent | pending | P1 | 01 |
| 03 | Verify and Run | pending | P2 | 02 |

## Acceptance Criteria

- `uv sync` installs `google-adk` + `litellm` cleanly.
- `uv run adk run deepseek_agent` → interactive chat; a weather question invokes `get_weather` and the reply reflects canned data.
- `uv run adk web` → agent selectable, chat works, event/trace panel shows the tool call.
- `.env` gitignored; `.env.example` committed with `DEEPSEEK_API_KEY=`.

## Dependencies / Prereqs

- User supplies a real DeepSeek API key into `.env` before running (planning/scaffolding does not need it).

## Open Questions

- None blocking. Confirm ADK still ~2.4.x at implementation time; adjust pin if a breaking 3.x landed.
