---
name: active-context
description: What's true about OROVA right now, with verification dates. Read this first every session
type: brain
created: 2026-07-03
status: active
tags: [brain, active, session-start]
---

# 🧭 Active Context — updated 2027-01-02

## Now

- **Offer (Mark, 2 Jan, [[0032-one-offer-and-target-customer]]):** managed Meta ads that bring qualified homeowner leads, with qualification, alerts and reporting. Not software.
- **Target:** US remodelers and custom home builders, then pool builders and HVAC. Remodelers have priority as client one. Terms: [[business-model]].
- **Reality:** no client has ever signed. No case studies. Never claim any.
- **Client one is manual (Mark, 2 Jan):** Meta sends leads to the client, who tracks them in their own sheet. Nova holds no client leads and delivery must not depend on Nova.
- **Next four weeks (Mark, 2 Jan):** get clients: 100 firms by hand, readiness, conversion. No more GitHub features.
- **Money:** $0 budget until the first paying client.
- **Nova's outreach, email and calling are OFF.** Mark sends DMs by hand, 5 new firms each weekday from 4 Jan, follow-ups on top. Claude researches and drafts, never contacts.
- **No agreement goes out until Mark approves it, and no campaign until the delivery test passes.** Mark dropped the lawyer step (3 Jan). Sales and discovery calls are fine. Take no payment and promise no start date.
- **Deploys:** Mark approves each. Nova must be healthy and a fresh backup verified first, or don't deploy.
- **Live (checked 2 Jan, 11:20 UTC):** build `9b474992e908`, Operational, db ok, backup verified 10:20 UTC, not degraded. The one offer and the server freeze fix (PR 341) are in it.

## Acquisition

- Reach 25 remodelers and 25 builders before drawing conclusions. Week of 4 to 8 Jan is 21 messages: 10 remodelers and 11 builders, one builder only on Friday; never add a weak firm to hit a ratio. Track the two separately.
- First DM: natural, one real question, no pitch, nothing unverified. Every one carries the opt-out line "If you'd rather I didn't follow up, just let me know." (Mark, 2 Jan). Reply within 2 to 6 hours when awake.
- One follow-up only, 4 to 5 US business days after the first message, no pitch or question, then stop (Mark, 3 Jan).
- Call hours: 10 PM to 1 AM Manila; 7 to 9 AM by appointment.
- A reply with no marketing interest: thank them, don't pitch or push. "Not interested" means no follow-up.
- Track: sent, replies, positive replies, interested, discovery calls, proposals, paying clients. Goal: 3 clients. A drafted message is not a sent one.
- The December test DMs don't count until Mark confirms they were sent.
- Friday 8 Jan checkpoints are on the outreach tracker's Results tab (internal, not benchmarks): [[2027-01-02-sales-kit-and-outreach-tracker]].
- Discovery calls check lead coverage: every 15 minutes is preferred, a longer written interval is fine if workable, otherwise decline.
- The sales kit is frozen until a real conversation shows a gap (Mark, 2 Jan). Ready to sell, not ready to deliver.
- No replies by the first Friday: check delivery, recipient and personalisation, then change only the opening message.
- Say the money plainly: about $3,500 a month all in, about $10,500 if they stay three months, which is not mandatory. No exclusivity promise.
- Client leads are grouped: qualified (budget confirmed by phone), needs confirmation, not qualified. Reports also show "awaiting client outcome". Start bands: remodelers 0-3 and 4-6 months; builders 0-6 and 7-12 (provisional).

## Not ready yet

- **Nova's client engine is not for client one.** Deletion and durable storage are in PR 344, unmerged, not tested on a real Drive. Never taken a lead from a real Meta page. Make no 30-day deletion promise.
- Agreement draft: not lawyer-checked, and its records and opt-out sections don't match the manual path.
- DTI, BIR and invoicing questions, and US rules (TCPA), are open.
- Privacy and terms pages need corrected, checked replacements before any ads run.
- The repo was still public on 2 Jan. Making it private takes those pages offline.
- The project's cloud threads don't run the repo's outbound gate. Ask Mark before any send, post, spend, delete or deploy.

## Nova and hosting

- Frozen: planner, personas, older lead finders, new AI agents, marketing automation. Don't expand the dashboard.
- Render gives 750 free hours a month, shared across the workspace. If used up, free services stop until next month: check `/health` weekly. The old "orova" service is suspended.
- `TARGET_NICHE` is set in Render and kept (Mark, 2 Jan); it overrides the built-in hunt list.

## Social

Faceless reels, IG + FB through Metricool at 23:00 SGT; LinkedIn through Buffer. Mark approves every post. Style: the `orova-reels` skill. Check Metricool for what is actually scheduled.

## Standing constraints

- `ZERO_BUDGET_MODE=1` and `CALLS_AUTOPILOT=0` stay on.
- `httpx==0.27.2` stays pinned.
- Sheets is a projection and a partial recovery tier, not a full database backup.
- Never start the app locally with production `.env`.
- The AI demo number goes in no copy; the one exception is [[0031-voice-platform-and-demo-number-after-a-yes]].
- Line 2 ("Never-Miss-A-Job") is paused. Med spas are excluded.

Rules: [[operating-brief]]. System map: [[ARCHITECTURE]]. Owner judgement: [[hermesclaw-orova/playbook/README|playbook]]. History: [[active-context-history-2026-11-to-2027-01]] and [[active-context-history-2026-07-to-10]].
