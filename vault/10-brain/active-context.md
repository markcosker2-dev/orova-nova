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

- **Direction (Mark, 2 Jan):** Nova is OROVA's internal tool, not a product to finish. The work is getting and serving clients: client acquisition, client delivery (the client engine), then Nova as an assistant.
- **Offer (Mark, 2 Jan, [[0032-one-offer-and-target-customer]]):** managed Meta ads that bring qualified homeowner leads, with qualification, alerts and reporting. Not software.
- **Target:** US remodelers and custom home builders first, equally. Pool builders and HVAC second. Price and terms: [[business-model]].
- **Reality:** no client has ever signed. No case studies. Never claim any.
- **Money:** $0 budget until the first paying client.
- **Outreach:** Nova's automated outreach, email and calling are OFF. From 4 Jan Mark hand-sends 5 new DMs each weekday (100 in four weeks), follow-ups on top. Claude drafts and researches, never contacts.
- **Deploys:** Mark approves each. Nova must be healthy and a fresh backup verified first, or don't deploy.
- **Nova (checked 2 Jan, 03:20 UTC):** awake and Operational, build `921031254a62`, db ok, backup verified 03:08 UTC, not degraded. It had logged nothing since 31 Dec 22:34 UTC until woken; cause unknown.

## Work order (Mark, 2 Jan)

1. **Protect:** account security and repo visibility, one set of business facts (PR 340), outbound permission gate (PR 338), server freeze fix (PR 341), these documents.
2. **First-client readiness:** rehearse a fake client delivery, test a real Meta lead, map each client's form fields, durable lead storage, deletion and opt-out, onboarding and report templates.
3. **Business:** daily outreach, prospect list, sales practice, client #1.

PRs 338, 340 and 341 were drafts, unmerged, when this was written. Check their state before relying on them.

**Frozen:** planner and personas, older lead finders, new AI agents, marketing automation. Simplify the dashboard; don't expand it.

## Not ready yet

- The client engine has never taken a lead from a real Meta page and has no way to delete a client's leads. Storage and deletion must be fixed before a client launches.
- Client leads live only in Nova's database and its Drive backup.
- The project's cloud threads don't run the repo's outbound gate. Ask Mark before any send, post, spend, delete or deploy.
- Privacy and terms pages need checked replacements before any ads run. Don't take the current ones down first.
- Agreement: a lawyer has not checked it. DTI and BIR registration are not done. TCPA review is open.

## Outreach scoreboard

Track: sent, replies, positive replies, interested, discovery calls, proposals, paying clients. Goal: 3 paying clients. A drafted message is not a sent one. Whether the 29–30 Dec test DMs were sent is unconfirmed until Mark checks.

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
