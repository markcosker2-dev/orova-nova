---
name: system-patterns
description: How the agent loop, approvals and firewall fit together
type: brain
created: 2026-07-03
status: active
---

# System Patterns

## Agent execution loop

1. Nova receives a goal → scopes the relevant tools (`_scope_tools()`).
2. **Semantic Firewall** validates each tool call before execution (rules in
   `config/firewall-rules.json`).
3. Circuit breaker prevents runaway execution; per-provider breakers open on
   repeated LLM failures and cool down.
4. Efficiency optimizer caches results to cut redundant calls.
5. Drift guard watches for goal deviation.
6. High-risk actions go through a **Telegram HITL approval** (approve/reject
   `APPROVAL-XXXX`, DB-persisted, single-use, 24h TTL).

## Scheduled lanes

A daemon thread runs them with the `schedule` library. The table, cadences and what gates each one are in [[ARCHITECTURE]] section 3; don't keep a second copy here.

## State & memory

- SQLite (`app/orova.db`) is the single source of truth; Drive backup + Drive-first
  restore survive Render's ephemeral disk.
- Task-scoped memory: sub-agents get relevant summaries, not full history.
- Secret redaction in the logging pipeline (`json_logger.redact_secrets`,
  added 2026-07-10 after a live token leak): env-derived secret values,
  Telegram bot-token URL paths, and credential query params are scrubbed in
  both the stdout JSON formatter and the dashboard log buffer. System traces
  and outreach data live in separate tables.
- The **vault** is the curated human/Claude-readable layer on top — never a DB
  mirror. `scripts/vault_pull.py` pulls leads, briefs, and learned strategies in.

## Linked

- [[claude-brain]] — the LLM routing + learning loop
- [[tech-context]] — runtimes, env vars, constraints
