---
name: program-2026-12-architecture
description: Current OROVA / Nova system map (3 Dec 2026), built from the code. Process model, the 9 worker lanes, endpoints, data stores, integrations and the gates on every side effect
type: doc
created: 2026-12-03
status: active
---

# OROVA / Nova architecture (as of 3 Dec 2026)

Built from the code at `f63263f`. Where this disagrees with older notes (e.g. [[HERMESCLAW_OROVA_MASTER]], July 2026), **this file wins**.

## 1. Diagram

```mermaid
flowchart LR
  subgraph Render["Render free web service (one process)"]
    API["FastAPI app.main<br/>60 endpoints, /health"]
    W["Worker thread app.worker<br/>schedule library, 9 lanes"]
    DB[("SQLite app/orova.db<br/>ephemeral disk")]
    API --- DB
    W --- DB
  end
  TG["Telegram bot<br/>POST /telegram (webhook)"] --> API
  API -->|alerts, briefs| TG
  MC["mission-control dashboard<br/>(served by API, key-protected)"] --> API
  RET["Retell (AI voice)<br/>HOLD: unfunded, unpublished"] -->|POST /api/retell/webhook| API
  CAL["Cal.com"] -->|POST /api/cal/webhook| API
  AM["AgentMail<br/>inbound replies only"] --> W
  W -->|every 3h + on shutdown| GD["Google Drive backup"]
  W <-->|projection + recovery tier| GS["Google Sheet 'OROVA CRM' / Leads"]
  W -->|discovery| REG["Licence and permit registries<br/>WA L&I, OR CCB, City of Seattle"]
  W -->|free LLM routing| LLM["Groq → Gemini → OpenRouter free"]
  MAKE["Make.com<br/>IG publisher OFF; CRM webhook ON"] -.-> GS
  subgraph Claude["Claude sessions (outside Nova)"]
    MET["Metricool: IG + FB Reels"]
    LI["Composio: LinkedIn posts, IG read"]
    TALLY["Tally form (published 2 Dec)"]
  end
```

## 2. Process model

- **One Render web service** (`render.yaml`, `Procfile`): `uvicorn app.main:app`. On free-tier Render the disk is ephemeral, so the SQLite DB is lost on redeploy unless it's restored from the Drive backup.
- **The worker is a daemon thread started in the FastAPI lifespan** (`start_worker_scheduler`), not a separate service. The lifespan shutdown runs a final Drive backup and then stops the worker.
- **Every lane runs through `_safe_job`** (`app/worker.py`). It contains exceptions so one failing lane can't starve the others (a July 2026 incident). With `ZERO_BUDGET_MODE=1` it skips the send and call lanes.
- **Free-tier sleep:** Render free services sleep when idle. `hf_keep_awake.py` and the external pings in the brief address this; live status needs a check (unverified here).

## 3. Worker lanes (`app/worker.py`, schedule set at the bottom of the file)

| Lane | Cadence | Does | Side effects | Gated by |
|---|---|---|---|---|
| 1 Fast | `APPROVAL_CHECK_MINUTES` | Checks approvals, executes approved calls | Retell calls | `ZERO_BUDGET_MODE`, `CALLS_AUTOPILOT=0`, the consent gate, DNC |
| 2 Slow | `HUNT_INTERVAL_MINUTES` | Lead hunting from registries | DB writes | daily limit, per-source switches |
| 3 Replies | `REPLY_CHECK_MINUTES` | Reply and drip monitoring | reads inbox | none |
| 4 Cold escalation | `COLD_CALL_CHECK_MINUTES` | Cold lead → call | Retell calls | `ZERO_BUDGET_MODE`, consent gate |
| 4b Phone-first | `PHONE_FIRST_CHECK_MINUTES` | Calls never-emailed leads | Retell calls | `ZERO_BUDGET_MODE`, `PHONE_FIRST_ENABLED`, consent gate |
| 5 Backup | every 3h | Drive backup | Drive write | none |
| 6 CEO brain | daily 17:00 UTC | Morning brief | Telegram message | none |
| 7 Health | every 2h | Pipeline health check | Telegram alert | `ZERO_BUDGET_MODE` |
| 8 Self-improvement | every 6h | Strategy learning | DB | held in $0 mode |
| 9 Drip | hourly | Sequence sender | email | `ZERO_BUDGET_MODE` |

**Global kill switch (added 3 Dec, Phase 1, slice 2):** `kill_switch_engaged()` in `app/core/hardening.py`. It's engaged by `OROVA_KILL_SWITCH=1` (env, wins) or the runtime `kill_switch` flag in `state_store`, and it **fails closed** if the flag can't be read. It's checked in `_safe_job` (every lane except backup), `trigger_retell_call`, AgentMail `send_outreach` and Gmail `send_email`. Telegram `/kill` and `/resume` come in Phase 2.

## 4. Gates on every side effect (`app/core`)

| Module | Owns |
|---|---|
| `approval_gate.py`, `skills/approval_workflow.py` | Human approval before sends |
| `call_consent.py` | AI-voice line-type + consent gate (since Aug 2026) |
| `dnc.py`, `compliance.py` | Suppression list, opt-outs, CAN-SPAM checks |
| `semantic_firewall.py`, `guardrails.py` | Prompt-injection and content guards |
| `circuit_breaker.py` | Backoff on failing external services |
| `lead_validator.py` → `_lead_repo.save_lead` | The storage gate, canonical for prospect data |
| `event_log.py` | Event log; whether the `events` table exists in production is unverified (see CLAUDE.md) |
| `.claude/hooks/outbound_gate.py` | **Claude sessions:** a permission prompt before any MCP post, send, schedule or delete (ADR-0027) |

## 5. HTTP surface (`app/main.py`, 60 routes)

- **Public:** `/health`, `/api/health`.
- **Webhooks:**
  - `/telegram` (bot);
  - `/api/retell/webhook`;
  - `/api/cal/webhook`.

  Each must verify a secret or signature; that's checked in the Phase 1 security pass.
- **Dashboard and API (key-protected):**
  - leads, clients, tasks, content, memory and chat;
  - actions (`hunt-leads`, `send-emails`, `resync-sheet`…);
  - observability (metrics, errors, traces, circuit breaker, firewall stats).

## 6. Data

- **SQLite** `app/orova.db`. The `leads` table is canonical for prospects, and `state_store` holds runtime state and chat history.
- **Google Sheet "OROVA CRM" → Leads:** a projection plus a partial recovery tier. It's not a full backup.
- **Google Drive:** full DB backups every 3h and on shutdown.
- **Prospect PII never goes in git.** Lists built in Claude sessions stay in the scratchpad or are handed to Mark.

## 7. Outside Nova (run from Claude sessions, approved by Mark)

- **Social:**
  - Reels are made with `.claude/skills/orova-reels` + `beatreel`, scheduled IG + FB through Metricool;
  - LinkedIn posts go through Composio;
  - the Make IG publisher is OFF.
- **The Tally interest form** (both service lines).
- **Line 2 delivery runs on Anthropic's Small Business plugin in each client's own Claude account**, not on Nova ([[0026-second-service-line-never-miss-a-job]]).

## 8. Root-level scripts (Phase 1 cleanup input)

15 files at the repo root, all last touched 21 Aug 2026:
- **10 scripts:** `check_auth.py`, `cleanup_db.py`, `diagnose_ai.py`, `health_check.py`, `hunt_leads.py`, `list_sheets.py`, `sanity_check_sheets.py`, `validate_system.py`, `verify_agent.py`, plus the `test_*.py` pair;
- **Windows starters:** `start_nova*.bat`;
- **other:** `orova_worker.service`, `requirements-mega.txt`.

**No app code imports any of them.** Only `pytest.ini` (the two `test_*.py`) and `requirements.txt` (a mention of `requirements-mega.txt`) reference them. They're candidates to move to `scripts/legacy/`; see [[PROGRESS]].
