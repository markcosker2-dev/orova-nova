---
name: tech-context
description: Runtimes, dependencies, env vars, and the hard constraints
type: brain
created: 2026-07-03
status: active
---

# Technical Context

How the parts fit: [[ARCHITECTURE]].

## Runtime

- Python and FastAPI in one Render free-tier Docker service (`Dockerfile`: Python 3.12).
- SQLite at `DATA_DIR/orova.db`. Render's disk is wiped on redeploy, so Drive backup and restore-on-boot carry the data across.
- Web stack pins: fastapi 0.165, starlette 1.10, anyio 4.16, httpx 0.27.2.

## LLM

Free tiers in order (`app/core/ai_client.py`): Groq `openai/gpt-oss-120b` → Google Gemini 2.5 Flash / Flash-Lite → OpenRouter `:free` models. Free catalogs change often; the code is the authority.

## Environment variables

The full list with notes is `.env.example`; values live in Render or a local `.env`, never in git. Safety switches: `ZERO_BUDGET_MODE` (on unless set to `0`), `CALLS_AUTOPILOT=0`, `OROVA_KILL_SWITCH`.

## Hard constraints

- `httpx==0.27.2` stays pinned (see `requirements.txt`).
- Render free tier: 512 MB RAM, ephemeral disk, can sleep. No browser scrapers there.
- Never start the app locally with production `.env`: it re-registers the Telegram webhook and starts jobs.

## Tests

`pip install -r requirements.txt pytest pytest-asyncio`, then `python -m pytest tests -q`. Gates: `scripts/compile_knowledge.py --check`, `scripts/check_secrets.py`, the ruff gate in CI. The latest passing count is in the newest session note.
