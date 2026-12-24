---
name: 0025-founding-client-offer
description: Owner decision 29 Nov 2026 — a $1,500/mo, 90-day founding-client offer for OROVA's first 3 clients; target HVAC replacement shops then advertising roofers
type: decision
created: 2026-11-29
status: active
tags: [pricing, icp, adr, owner-mandate]
---

# ADR-0025 — Founding-client offer: $1,500/mo for the first 3 clients

**Status:** Accepted · **Date:** 2026-11-29 · **Decided by:** Mark ("yeah let's go this route", after Claude's pricing recommendation)

## Context

Standard packages are $3,000–5,000/mo plus $2,000–2,500 ad spend: **~$6,500–7,500/mo all-in** (`knowledge/facts/company.json`). Two problems with charging that to the new ICP ([[0024-icp-widens-to-residential-trades]]):

1. **It fails OROVA's own qualifying test.** "One extra job must cover the all-in" fails for residential HVAC/roofing jobs. Claude's rough, **unverified** job-size estimate is $10–25k, leaving a few thousand dollars of margin.
2. **OROVA has no clients, no case studies and no results.** A $6,500/mo ask from a new agency is the hardest possible sale.
   - Market anchors: one vendor sells roofing appointments at $150–250 each; freelancers sell lead ads for modest monthly fees. Both are single or vendor sources, **unverified**.

The August note `first_client_pilot` already held that client #1 buys proof, not revenue, and that a discount must be paid for with rights.

## Decision

- **Founding-client offer:** **$1,500/mo** management fee, **90 days**, **first 3 clients only**, then month to month at the same fee.
- **Ad spend: minimum $2,000/mo** ($2,000–2,500 recommended), paid by the client directly to Meta. Mark set the floor on 29 Nov: below about $2,000 a Meta campaign doesn't get enough data to optimise. **All-in: ~$3,500–4,000/mo.** That passes the one-extra-job test only for higher-ticket replacement/install work and full reroofs, so qualify on typical job size.
- **Paid for with rights, written at signature:**
  - a testimonial and case-study permission, *only if results are real*;
  - the post-founding price for new clients, **$2,500–3,000/mo once 3 documented results exist**.
- **Standard packages stay** for larger shops and custom builders.
- **Target order:**
  1. Residential HVAC replacement shops in Seattle with 5–49 permits in 90 days (85 found from city data).
  2. Seattle/Portland roofers already running Meta ads.

  Plumbing and electrical service-call shops wait.
- **Unchanged rules:**
  - Only Mark quotes the price. Nova and the Retell agents never state any price.
  - The offer is never called "free" or a "trial", and carries no guarantee.

## Amendment, 23 Dec 2026 (decided by Mark)

- **Leaving:** each month is paid up front and not refunded. After month one, either side can stop with 14 days' written notice, and the service runs until the notice ends. If the 14 days run past the next invoice date, the client pays only for those extra days at the daily rate (monthly fee ÷ 30). This replaces the fixed three months (then 30 days' notice) on the offer page.
- **Start of month one (Mark, 24 Dec):** the day the ads go live, or 14 days after payment if OROVA is still waiting on the client.
- **Why:** with no results to show, tying an owner to about $3,500 at signing is an easier yes than $10,500. The cost is up to $3,000 in lost fees if a client quits after month one.
- The price is unchanged: $1,500 a month for the first three months, then $2,000 (set 15 Dec).

## Consequences

- **Easier:** the offer passes its own maths; a yes is lower-risk for the contractor; proof can arrive within 90 days.
- **Harder:** revenue per client is low. Mark's time is the real cost, so 3 slots is a hard cap.
- **Canonical owner:** `knowledge/facts/company.json` → `pricing.founding_client_offer`. `business_context.json` and `facts.md` are projections.
- **Revisit:** after 3 founding clients, or after 20 completed presale asks with fewer than 2 interest forms.
