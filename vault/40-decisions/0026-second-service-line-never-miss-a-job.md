---
name: 0026-second-service-line-never-miss-a-job
description: Owner decision 2 Dec 2026. OROVA runs a second, separate service line (working name "Never-Miss-A-Job") for missed calls, quote follow-up and reviews, with its own offer, list and pipeline
type: decision
created: 2026-12-02
status: active
tags: [offer, service-line, adr, owner-mandate]
---

# ADR-0026: A second service line, "Never-Miss-A-Job"

**Status:** Accepted (structure); prices and guarantee **pending** · **Date:** 2026-12-02 · **Decided by:** Mark ("it's going to be a separate service from OROVA", then "OROVA is not just a lead gen agency... do what's best")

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
| Fixes | Not enough leads, slow replies to ad leads | Missed calls, unfollowed quotes, few reviews |
| Offer | [[0025-founding-client-offer]] | Pending (see below) |
| Needs ad spend | Yes (client pays Meta) | No |
| Prospect list / test cells | Seattle + Portland × HVAC + roofing ([[0024-icp-widens-to-residential-trades]]) | To be set by Mark; not mixed into Line 1's list |

A client can buy either line or both. Each line has its own offer, its own prospect list and its own outreach copy. Line 2 does not change Line 1's offer, ICP cells or the Reels running 2–14 Dec.

**Pending (Mark decides; nothing is quoted until then):**
- **Prices.** The laptop session drafted these:

  | Plan | Setup | Monthly |
  |---|---|---|
  | Starter | $497 | $297 |
  | Growth | $997 | $597 |
  | Pro | $1,497 | $997 |

  A founding rate of Growth at $397/mo for 3 months was also drafted. These are drafts, not decisions. When Mark confirms them, they go into `knowledge/` (ADR-0005), the single source for prices.
- **Guarantee.** "One extra job in 30 days or month 2 is free" stays out of all copy until Mark decides. If kept, it must define "extra job" in writing in the client agreement.
- **Name.** "Never-Miss-A-Job" is a working name.
- **Cities.** Phoenix, Houston and Tampa are proposed, not decided.

**Rules that apply to Line 2, because it sells under OROVA:**
- **No demo number in any copy** ([[0018-the-prospect-initiates-the-demo-call]]). The laptop playbook's scripts put it in first messages; that part is overridden. The Retell demo is also still on HOLD (unpublished, unfunded).
- Mark quotes prices; Nova and the Retell agents never do.
- Never invent results, clients, urgency, trials or consent. "Free" only for genuinely free things, such as the checklist.
- **Outreach stays paused except Mark's hand-sent, approved messages.** The playbook's "30 calls or 50 messages a day" target needs a fresh owner decision on channel and volume. Cold calls or texts to cell phones with an autodialer or AI voice need prior express consent (FCC 24-17, TCPA).
- **The 108-row list is not imported into Nova or the CRM.** It was built from Google Maps listings, which CLAUDE.md rules out as a source. Line 2 lists get built from licence and permit registries, as Line 1's are. Prospect data never goes in git.
- $0 budget still applies until the first paying client. Its setup costs (about $100–150, per the playbook) need Mark's approval first.

## Consequences

- **Easier:** one company, one brand and one set of social accounts, with a second product that needs no ad spend. That suits shops that won't spend $2,000/mo on Meta. The Reels' "who answers after 5pm?" angle fits both lines.
- **Harder:** two offers to keep apart in copy, and Mark's time is split. Line 1's first test (Reels 2–14 Dec, DMs from 3 Dec) gets its full run first.
- **Given up:** the laptop playbook's demo-number-first scripts, the unbacked guarantee, and Google Maps lists.
- **Fits the extension-first rule:** Line 2 reuses the existing pieces: the storage gate, the evidence ledger, the event log and the Retell agent. It adds an offer, not a new system.
