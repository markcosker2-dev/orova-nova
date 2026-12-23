---
name: 0031-voice-platform-and-demo-number-after-a-yes
description: Demo number accepted 23 Dec (after a yes only). Platform and client-call parts still proposed. Stay on Retell; allow the demo number only in a reply to someone who said yes; homeowner-calls-first before any AI-placed client call
type: decision
created: 2026-12-23
status: active
tags: [adr, retell, voice, consent]
---

# ADR-0031: Voice platform, and the demo number only after a yes

**Status:** Point 2 (demo number) **accepted by Mark, 23 Dec 2026**: "Yes, test it after they say yes". It replaces the blanket "no demo number in any copy" rule for that one case. No prospect gets the number until all 10 test calls pass. Points 1, 3 and 4 are still proposed. `CALLS_AUTOPILOT=0` is unchanged.

## Context
Mark asked (23 Dec) for a fresh look at Retell vs Vapi, AI calls to clients' leads, and a demo number in outreach. [[0018-the-prospect-initiates-the-demo-call]] approved the number in hand-sent DMs; the operating brief, [[0026-second-service-line-never-miss-a-job]] and CLAUDE.md later held it back because the line was untested and unfunded.

## Proposal
1. **Platform:** Retell. Nova's webhook, consent lock and tests already target it. Vapi is the backup for a $0 demo line (free inbound US number, vendor claim).
2. **Demo number:** never in a first message. Hand-sent only to someone who replied and said yes to trying it, after 10 clean test calls. Stop date for the test: 31 Jan 2027.
3. **Client leads:** first a "call us" button on the client's form (office rings first, AI as backup). AI-placed calls only with that client's ticked box, a cleared state and a lawyer's review.
4. The demo agent introduces itself as OROVA's AI, not Nova (Nova is internal), and describes the one current service.

## Must be fixed in code before any AI-placed client call
- `ai_call_allowed` reads a ledger keyed by phone only; it ignores the per-client tick box that `client_engine.contact.consent_status` checks.
- Any number cached as `landline` skips consent, with no check that it is a business.
- `inbound_call` is an accepted consent source, against the "covers that call only" rule in [[03-consent-suppression-spec]].
- `/api/retell/webhook` treats every call as OROVA's own cold call (outcome log, Mark's calendar).
- Consent proof must live somewhere more durable than Render's free disk.

All latent today: `ZERO_BUDGET_MODE` and the empty `AI_CALL_ALLOWED_STATES` block every AI call.

## Consequences
Mark can try the demo idea at $0 without changing first-message rules. Costs: another thing to maintain, and it shows call handling rather than ads.
