---
name: 0026-second-service-line-never-miss-a-job
description: PAUSED 15 Dec 2026 (Mark), OROVA sells Line 1 only for now. Owner decision 2 Dec 2026. OROVA runs a second, separate service line (working name "Never-Miss-A-Job") for missed calls, quote follow-up and reviews, with its own offer, list and pipeline
type: decision
created: 2026-12-02
status: active
tags: [offer, service-line, adr, owner-mandate, paused]
---

# ADR-0026: A second service line, "Never-Miss-A-Job"

> [!warning] Paused on 2026-12-15 (Mark's decision)
> Mark, 15 Dec: "remove the Never-Miss-A-Job for now and just focus on the lead gen part till we are able to grow more income". Line 2 is **paused, not dropped**. OROVA sells Line 1 (Meta leads + fast follow-up, [[0025-founding-client-offer]]) only until income grows. The prices, this ADR and the offer page are kept. The switch is `pricing.never_miss_a_job.active` in `knowledge/facts/company.json` (now `false`): while it is off, Nova's new-shop finder pitches Line 1 only and the dashboard hides Line 2. The Line 2 reels (16, 18 and 21 Dec on IG/FB in Metricool; 18, 21 and 23 Dec on LinkedIn in Buffer) were moved back to drafts. To restart Line 2: Mark's OK, set `active` to `true`, then reschedule those drafts. See [[2026-12-15-pause-never-miss-a-job]].

**Status:** Accepted, paused 2026-12-15 · **Date:** 2026-12-02 · **Decided by:** Mark ("it's going to be a separate service from OROVA", "OROVA is not just a lead gen agency... do what's best", then "keep the prices, do what's best for this line, I want it to use Anthropic's Small Business plugin"). Where Mark said "do what's best", Claude made the call, marked *(Claude)* below.

## Context

On 2 Dec Mark planned a new service in a separate Claude session on his laptop ("Claude for small businesses plan"). It produced:
- a playbook for a "Never-Miss-A-Job System": an AI receptionist that answers calls 24/7, a text back to missed callers, follow-up on open quotes, and Google review requests;
- draft prices;
- sales scripts;
- a 108-row HVAC list for Phoenix, Houston and Tampa.

The playbook stays on Mark's laptop and is **not in this repo**.

OROVA's current offer ([[0025-founding-client-offer]]) is Meta ads plus fast follow-up on the leads they bring in. The new service fixes a different leak: calls and quotes the shop already gets but loses. Mark wants it run as its own service, and OROVA treated as more than a lead-gen agency.

## Decision

**OROVA is a company with two service lines, sold separately:**

| | Line 1: Meta leads + fast follow-up | Line 2: Never-Miss-A-Job (working name) |
|---|---|---|
| Fixes | Not enough leads, slow replies to ad leads | Unanswered enquiries, unfollowed quotes, few reviews |
| Offer | [[0025-founding-client-offer]] | $297–997/mo plans + founding offer (see below) |
| Needs ad spend | Yes (client pays Meta) | No |
| Prospect list / test cells | Seattle + Portland × HVAC + roofing ([[0024-icp-widens-to-residential-trades]]) | Seattle shops not running Meta ads, HVAC first |

A client can buy either line or both. Each line has its own offer, its own prospect list and its own outreach copy. Line 2 does not change Line 1's offer, ICP cells or the Reels running 2–14 Dec.

**Decided on 2 Dec (canonical values in `knowledge/facts/company.json` → `pricing.never_miss_a_job`):**
- **Prices (Mark kept the draft):**

  | Plan | Setup | Monthly | Includes |
  |---|---|---|---|
  | Starter | $497 | $297 | Every web form and email enquiry (incl. Facebook lead alerts that arrive by email) gets a drafted reply the owner approves; review replies |
  | Growth | $997 | $597 | Starter, plus quote follow-up, review requests to finished jobs and an up-to-date CRM |
  | Pro | $1,497 | $997 | Growth, plus weekly social posts and a monthly business report |

  **Founding offer:** the first 3 clients get Growth with no setup fee at $397/mo for 3 months. In return: a testimonial and case-study permission, *only if results are real*. After that, standard Growth, month to month.
- **Delivery engine: Anthropic's Small Business plugin (Mark).** It runs in the client's own Claude account, connected to their own tools (Gmail, Google Calendar, a CRM such as HubSpot's free tier). OROVA sets it up and manages it monthly. The client pays their own Claude subscription and tool costs. The plugin skills mapped to each plan:
  - Starter: `speed-to-lead`, `review-reputation` (reply drafts);
  - Growth adds `reactivate` + `outreach-composer` (quote follow-up), `review-reputation` (review requests), `crm-autopilot`, `call-list`;
  - Pro adds `social-content-engine` and `business-pulse` / `report-builder`;
  - setup uses `smb-onboard` (voice profile, qualification criteria, weekly cadence).

  The plugin **never sends on its own**: it drafts, and the owner approves every message. That matches OROVA's rule that AI drafts and deterministic steps or people own sends.
- **What the plugin can't do, so it's out of the offer *(Claude)*:** it doesn't answer phone calls or text missed callers. Its RingEx Chat connector only posts hot leads to a team chat, and it has no call logs. The laptop draft's "AI receptionist 24/7" and "missed-call text-back" are **removed from the plans** until a phone tool is approved and funded. The Retell agent is on HOLD, and texting needs A2P 10DLC registration and consent. Selling them now would promise something we can't deliver.
- **Guarantee: none *(Claude)*.** OROVA has no results yet to back "month 2 free", and Line 1 carries no guarantee either ([[0025-founding-client-offer]]). Revisit after 3 documented results.
- **Name: "Never-Miss-A-Job" *(Claude)*.** It says what the service does.
- **Who and where *(Claude)*:** Seattle home-service shops that are **not** running Meta ads, HVAC first. Shops already running ads get the Line 1 offer instead, so no shop gets two pitches. This builds on the Seattle presence the Reels and DMs are creating, rather than splitting attention across three new cities.

**Rules that apply to Line 2, because it sells under OROVA:**
- **No demo number in any copy** ([[0018-the-prospect-initiates-the-demo-call]]; one exception since 23 Dec, only after a prospect says yes: [[0031-voice-platform-and-demo-number-after-a-yes]]). The laptop playbook's scripts put it in first messages; that part is overridden. The Retell demo is also still on HOLD (unpublished, unfunded).
- Mark quotes prices; Nova and the Retell agents never do.
- Never invent results, clients, urgency, trials or consent. "Free" only for genuinely free things, such as the checklist.
- **Outreach stays paused except Mark's hand-sent, approved messages.** The playbook's "30 calls or 50 messages a day" target needs a fresh owner decision on channel and volume. Cold calls or texts to cell phones with an autodialer or AI voice need prior express consent (FCC 24-17, TCPA).
- **The 108-row list is not imported into Nova or the CRM.** It was built from Google Maps listings, which CLAUDE.md rules out as a source. Line 2 lists get built from licence and permit registries, as Line 1's are. Prospect data never goes in git.
- $0 budget still applies until the first paying client. The plugin itself costs OROVA nothing: it runs in the client's account, on the client's subscription.

## Consequences

- **Easier:** one company, one brand and one set of social accounts, with a second product that needs no ad spend. That suits shops that won't spend $2,000/mo on Meta. The Reels' "who answers after 5pm?" angle fits both lines.
- **Harder:** two offers to keep apart in copy, and Mark's time is split. Line 1's first test (Reels 2–14 Dec, DMs from 3 Dec) gets its full run first.
- **Given up:** the laptop playbook's demo-number-first scripts, the unbacked guarantee, Google Maps lists, and (for now) phone answering and missed-call texts.
- **Fits the extension-first rule:** Line 2 reuses the existing pieces: the storage gate, the evidence ledger, the event log and the Retell agent. It adds an offer, not a new system.
