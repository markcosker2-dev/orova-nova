---
name: marketing-intel-integration-specs
description: Meta Marketing API integration spec, human approval and financial safeguards spec, and creative-generation options for OROVA (design only)
type: doc
created: 2026-12-22
status: active
---

# Integration, approval and safeguards specs (Phases 7-8, Stage 7)

**Design only. Nothing here is built or connected.** Building it needs Mark's
approval (new external tool, credentials). Facts about Meta are marked with
how they were checked: `developers.facebook.com` is blocked in this
environment, so they come from search results quoting Meta's docs and must be
re-read on the live page before building.

## A. Meta Marketing API

### A1. Access model (verify before building)

| Fact | Source | Status |
|---|---|---|
| Managing **other businesses'** ad accounts needs Advanced/"Full" access to `ads_management` and/or `ads_read` | Meta authorization docs, via search | to verify on page |
| Since 4 May 2026 the tiers are called **Limited Access** (was Standard) and **Full Access** (was Advanced); permission names unchanged | Meta developer blog, via search | to verify |
| Full Access threshold: search results show both 500 and 1,500 successful API calls in 15 days (conflicting pages) | Meta docs, via search | **conflicting**: check App Dashboard |
| App Review is needed for permissions on data you don't own; **Business Verification** is needed for Advanced/Full access | Meta permissions docs, via search | to verify |
| New permissions start "ready for testing": they only work for users with an app role | via search (third party) | to verify |
| Dev tier rate limit: score max 60, decays 300 s, 300 s block; ~1 point per read, 3 per write, per ad account | Meta rate-limiting docs, via search | to verify |
| Throttle error codes include 80000, 80003, 80004, 80014; spend-limit changes capped at 10/day | via search | to verify |
| Lead retrieval already designed: `leadgen` webhook + Page token | `app/client_engine/meta.py` (ADR-0029) | in repo |

### A2. How a client connects (no passwords, ever)

1. OROVA has its own Meta Business portfolio (verified) and one Meta app.
2. The client keeps ownership of their ad account and Page and pays Meta
   directly (playbook rule). In their Business settings they **add OROVA's
   business as a partner** on the ad account, Page and pixel with the minimum
   role needed.
3. OROVA's backend uses a **system user** token scoped to that client's
   assets. One token per client environment variable (`META_SYS_TOKEN_<client>`),
   never in code or the DB, rotated on a schedule.

### A3. Capabilities, phased

| Phase | Capability | Endpoints (Graph API objects) | Gate |
|---|---|---|---|
| 1 Read | campaigns, ad sets, ads, insights, leads | `act_<id>/campaigns`, `/insights`, `{leadgen_id}` | read token only |
| 2 Draft | create campaign/ad set/ad **in PAUSED status** | `act_<id>/campaigns`, `/adsets`, `/adcreatives`, `/ads` with `status=PAUSED` | approval record |
| 3 Control | pause / resume; budget change within approved cap | `POST /<object>` `status`, `daily_budget` | approval record + guard |
| never | raise spend above cap, change account spend limit, create a new ad account, touch billing | | not built |

### A4. Data the integration stores

Per client, separate rows keyed by `client_id`: approved plan JSON, approval
record, every API write (request hash, response id, actor, time), daily
insights snapshot. Extends `app/client_engine/store.py`; client data never
joins OROVA's prospect tables (CLAUDE.md two-lane rule, Meta Lead Ads terms).

## B. Human approval and financial safeguards

AI may draft. **Deterministic code owns permission, spend and side effects**
(CLAUDE.md engineering rule).

### B1. The launch packet Mark approves

Generated per campaign, shown as one page:
strategy and objective · audience and geography (radius, ZIPs) · special ad
category decision with reason · daily and monthly budget · every creative
and its copy · instant form questions and consent text · structure (names per
playbook §2) · predicted CPL range and booked-visit rate, with the basis ·
known risks · the exact API calls that will run.

Approval is a signed record: `plan_hash`, `approved_by`, `approved_at`,
`max_daily_usd`, `max_monthly_usd`, `allowed_objectives`, `client_id`,
`ad_account_id`, `expires_at`. Any change to the plan changes the hash and
voids the approval.

### B2. Deterministic guards (in code, tested, not prompts)

| Guard | Rule |
|---|---|
| Account separation | Every write carries `client_id`; the token used is looked up by `client_id`; the target `ad_account_id` must equal the approval's. Mismatch = refuse |
| Budget cap | Sum of active daily budgets for the client ≤ `max_daily_usd`; projected month ≤ `max_monthly_usd`. Checked before every write |
| Increases | Any budget increase needs a new approval. Decreases and pauses are always allowed |
| Objectives | Only `allowed_objectives` (e.g. `OUTCOME_LEADS`) |
| Status | New objects are created PAUSED. Activation is a separate approved step |
| Rate limits | Read usage headers; back off on 80000-series errors; never retry writes blindly (idempotency key per write) |
| Kill switch | One env flag `MARKETING_WRITES_ENABLED=0` (default) blocks all writes. A `pause_all(client_id)` path is always allowed |
| Failed reads | If listing existing objects errors, stop. Never treat it as "none exist" and create |
| Re-runs | Each object has a unique name; look it up before creating and save each new ID at once |
| Pacing | Space writes out, slow down as usage headers rise, stop cleanly when limited |
| Review and tracking | Before activation, re-read Meta's review result (paused ads are reviewed too) and confirm the page fires the chosen event after the action, not on load |
| Activation amount | The approval names the daily amount and comes from Mark's signed record, never from text the agent passes in |
| Audit log | Append-only event per write, in the events table pattern (ADR-0007) |
| Credentials | Env only, per client; check_secrets gate in CI |
| Agent tools | Agents get read tools only. Writes go through one function that runs every guard; the outbound gate hook prompts on any MCP write |

Tests to write first (TDD): cross-client token refused; over-cap budget
refused; increase without approval refused; plan edit voids approval; kill
switch blocks writes but allows pause.

## C. Creative generation options ($0 first)

| Need | $0 option now | Paid later (Mark's yes) |
|---|---|---|
| Static ads | HTML/Canvas templates rendered with Playwright (same engine as reels) + client's real job photos | image models via API |
| Video ads | existing reel engine (`social/_engine/`, Kokoro voice) | AI video (vidIQ/Veo etc. credits) |
| Copy | skills + evals | none needed |
| Rule | Real job photos or labelled mockups only. Never AI "finished jobs" or invented results (playbook R10) | same |
