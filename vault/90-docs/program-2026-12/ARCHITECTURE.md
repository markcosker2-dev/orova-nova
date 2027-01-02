---
name: program-2026-12-architecture
description: Current OROVA / Nova system map (2 Jan 2027), built from the code. Process model, the scheduled lanes, endpoints, data stores, integrations and the gates on every side effect
type: doc
created: 2026-12-03
status: active
---

# OROVA / Nova architecture (as of 2 Jan 2027)

Built from the code on `main` at `9b47499` (live 2 Jan 2027, PR 341). Where this disagrees with older notes (e.g. [[HERMESCLAW_OROVA_MASTER]], July 2026), **this file wins**.

## 1. Diagram

```mermaid
flowchart LR
  subgraph Render["Render free web service (one process)"]
    API["FastAPI app.main<br/>dashboard, webhooks, client engine, /health"]
    W["Worker thread app.worker<br/>scheduled lanes"]
    DB[("SQLite DATA_DIR/orova.db<br/>ephemeral disk")]
    API --- DB
    W --- DB
  end
  META["Client Meta lead forms<br/>(not yet connected)"] -->|POST /api/meta/leadgen/webhook| API
  TG["Telegram bot<br/>POST /telegram (webhook)"] --> API
  API -->|alerts, briefs| TG
  MC["mission-control dashboard<br/>(served by API, key-protected)"] --> API
  RET["Retell (AI voice)<br/>HOLD: unfunded, unpublished"] -->|POST /api/retell/webhook| API
  CAL["Cal.com"] -->|POST /api/cal/webhook| API
  AM["AgentMail<br/>inbound replies only"] --> W
  W -->|hourly + on shutdown| GD["Google Drive backup"]
  W <-->|projection + recovery tier| GS["Google Sheet 'OROVA CRM' / Leads"]
  W -->|discovery| REG["Licence and permit registries<br/>WA L&I, OR CCB, City of Seattle"]
  W -->|free LLM routing| LLM["Groq → Gemini → OpenRouter free"]
  subgraph Claude["Claude sessions (outside Nova)"]
    MET["Metricool: IG + FB Reels"]
    LI["Buffer: LinkedIn posts"]
  end
```

## 2. Process model

- **One Render web service** (`render.yaml`, `Procfile`): `uvicorn app.main:app`. On free-tier Render the disk is ephemeral, so the SQLite DB is lost on redeploy unless it's restored from the Drive backup.
- **The worker is a daemon thread started in the FastAPI lifespan** (`start_worker_scheduler`), not a separate service. The lifespan shutdown runs a final Drive backup and then stops the worker.
- **Every lane runs through `_safe_job`** (`app/worker.py`). It contains exceptions so one failing lane can't starve the others (a July 2026 incident). With `ZERO_BUDGET_MODE` on (the default) it skips lanes 1, 4, 4b, 7, 8 and 9, and lane 2 once 20 or more leads are stored.
- **Free-tier sleep:** Render free services can sleep; while asleep no lane runs. Read `/health` before assuming Nova is up.
- **Boot restore:** when the database is empty, Nova restores the newest Drive backup, and falls back to the Google Sheet (leads only). A failed restore marks the run degraded so it can't overwrite the good backup.
- **Manual lane runs** (`POST /api/worker/trigger/lane/{n}`) run on their own thread, and a second press is refused while one is going.
- **Render hours:** 750 free hours a month shared across the workspace; when used up, free services stop until next month.

## 3. Worker lanes (`app/worker.py`, schedule set at the bottom of the file)

| Lane | Cadence | Does | Side effects | Gated by |
|---|---|---|---|---|
| 1 Fast | `APPROVAL_CHECK_MINUTES` | Checks approvals, executes approved calls | Retell calls | `ZERO_BUDGET_MODE`, `CALLS_AUTOPILOT=0`, the consent gate, DNC |
| 2 Slow | `HUNT_INTERVAL_MINUTES` | Lead hunting | DB writes | daily limit, per-source switches, $0-mode cap; `TARGET_NICHE` (set in Render) overrides the built-in hunt list |
| 2b New shops | daily 07:30 Manila | Up to 5 new-shop leads as `DM Ready` | DB writes | research only |
| 3 Replies | `REPLY_CHECK_MINUTES` | Reply and drip monitoring | reads inbox | kill switch |
| 4 Cold escalation | `COLD_CALL_CHECK_MINUTES` | Cold lead → call | Retell calls | `ZERO_BUDGET_MODE`, consent gate |
| 4b Phone-first | `PHONE_FIRST_CHECK_MINUTES` | Calls never-emailed leads | Retell calls | `ZERO_BUDGET_MODE`, `PHONE_FIRST_ENABLED`, consent gate |
| 5 Backup | hourly | Drive backup (an unchanged DB is not re-uploaded) | Drive write | runs even with the kill switch on |
| 6 CEO brain | daily 08:00 Manila | Morning brief | Telegram message | kill switch |
| 6b–6d Owner reports | daily 19:47, Sunday 19:00, Monday 09:00 Manila | Engagement reminder, DM scorecard, weekly plan | Telegram to Mark only | kill switch |
| 7 Health | every 2h | Pipeline health check | Telegram alert | `ZERO_BUDGET_MODE` |
| 8 Self-improvement | every 6h | Strategy learning | DB | held in $0 mode |
| 9 Drip | hourly | Sequence sender | email | `ZERO_BUDGET_MODE` |

**Global kill switch (added 3 Dec, Phase 1, slice 2):** `kill_switch_engaged()` in `app/core/hardening.py`. It's engaged by `OROVA_KILL_SWITCH=1` (env, wins) or the runtime `kill_switch` flag in `state_store`, and it **fails closed** if the flag can't be read. It's checked in `_safe_job` (every lane except backup; manual lane triggers obey it too), `trigger_retell_call`, AgentMail `send_outreach` and Gmail `send_email`. Telegram `/kill` and `/resume` set the runtime flag.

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
| `.claude/hooks/outbound_gate.py` | **Claude sessions:** a permission prompt before outward MCP actions and deploy commands (ADR-0027) |

## 5. Client engine (`app/client_engine/`, [[0029-client-engine-inbound-meta-leads]])

- **Flow:** signed Meta webhook (or manual entry) → `client_leads` table → rule-based hot / warm / not-a-fit → draft first reply and alert to OROVA's Telegram → a person records replied, booked, outcome or opt-out → per-client report.
- **Sends nothing.** An automatic reply path exists but has no registered channel.
- **Not used for client one** (Mark, 2 Jan): that is delivered by hand. Deletion and durable storage are built in PR 344, not merged.
- **Not proven** against a real Meta page. **No way to delete a client's leads yet.** Data is only in SQLite and the Drive backup.
- **Demo:** `/api/client-engine/demo` runs on fictional data.

## 6. HTTP surface

- **Public:** `/health`, `/api/health`.
- **Webhooks:**
  - `/api/meta/leadgen/webhook` (client lead forms);
  - `/telegram` (bot);
  - `/api/retell/webhook`;
  - `/api/cal/webhook`.

  Each must verify a secret or signature.
- **Dashboard and API (key-protected):**
  - leads, clients, tasks, content, memory and chat;
  - actions (`hunt-leads`, `send-emails`, `resync-sheet`…);
  - observability (metrics, errors, traces, circuit breaker, firewall stats).

## 7. Data

- **SQLite** `DATA_DIR/orova.db`. The `leads` table is canonical for OROVA's prospects, `client_leads` for clients' leads (never pooled), and `state_store` holds runtime state and chat history.
- **Google Sheet "OROVA CRM" → Leads:** a projection plus a partial recovery tier. It's not a full backup.
- **Google Drive:** full DB backups hourly and on shutdown; the newest 5 are kept. `/health` reports when the last one was verified.
- **Prospect PII never goes in git.** Lists built in Claude sessions stay in the scratchpad or are handed to Mark.

## 8. Outside Nova (run from Claude sessions, approved by Mark)

- **Social:**
  - Reels are made with `.claude/skills/orova-reels` + `beatreel`, scheduled IG + FB through Metricool;
  - LinkedIn posts go through Buffer;
  - Make is retired.
- **Deploys:** merging to `main` deploys on Render unless the merge message has `[skip render]`. Release gate: [[operating-brief]] section 9.

## 9. Root-level scripts

`diagnose_ai.py`, the Windows starters `start_nova*.bat` and `requirements-mega.txt` remain.
