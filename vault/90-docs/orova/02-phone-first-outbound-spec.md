---
name: orova-phone-first-outbound-spec
description: Phone-first rewrite of the ai-marketing-skills outbound-engine workflow for residential contractors — email removed, ICP and scoring ideas kept, every step gated
type: doc
created: 2026-11-29
status: active
---

# Phone-first outbound workflow spec (SPEC ONLY, nothing runs)

Adapted from `ericosiu/ai-marketing-skills/outbound-engine` (MIT). No code was reused. Email steps are removed; outbound email is out of scope (ADR-0021). **Outbound calls are made by Mark, by hand.** Retell is never used for outbound cold calls: an AI voice is an "artificial or prerecorded voice" needing prior express consent (FCC 24-17, **verified**, see `03-consent-suppression-spec.md`). Each campaign needs Mark's explicit approval.

## Original → phone-first mapping

| outbound-engine step | Phone-first version |
|---|---|
| Instantly account audit, warm-up | **Line readiness:** caller ID is a real OROVA number with CNAM showing "OROVA"; calling hours set; suppression and DNC scrub working (fail-closed) |
| ICP template (titles, size, signals, anti-ICP) | Kept: trade × metro cell (ADR-0024), owner-operator, 5–50 staff, replacement/install work, buying signal present |
| Lead pipeline (Apollo → email finder → Instantly) | Signal source (permits, hand-collected Ad Library) → CSV import (Research Hold) → enrichment (owner name, business line) → scrub |
| Email copy + expert-panel scoring to 90/100 | **Call script** + 30-sec voicemail scored by the same panel idea: clarity, honesty (claims-gate), first-10-seconds relevance, one specific ask, easy "no" |
| Sequence (4–5 emails) | **Touch plan:** call 1 → voicemail; call 2 at a different time of day after 2–3 business days; then stop. No auto-dialler, no AI voice, no texts to people who haven't opted in |
| Capacity: accounts × emails/day | Capacity: Mark's calling hours × ~20–30 dials/hour (planning assumption, **unverified**; measure in week 1) |
| Metrics: open/reply rate | Metrics: connect rate, conversations, booked calls, cost per booked call (`orova-experiments` skill) |
| Human review gate before API writes | Kept and strengthened: no lead is called until Mark releases it by name |

## Scoring (extend `score_lead_icp`, don't fork it)

Keep Nova's deterministic 0–100 score. Add evidence fields, with weights to be set from real outcomes (none exist yet):
- **Signal recency:** a permit or new ad in the last 30 days.
- **Cross-signal:** two independent sources (e.g. permits *and* active ads) flag the same business. This is the outbound-engine idea, and the strongest buying signal.
- **Size band:** 5–49 permits in 90 days (Seattle HVAC first pull: 85 contractors).
- **Reachability:** a published business line plus a named owner.
- **Anti-ICP:** franchises with in-house marketing, med spas, service-call-only shops, any number on suppression or DNC.

## Per-call flow (Mark dialling)

1. Preflight per number (`ai_call_allowed`-style gate, but for manual calls):
   - suppression list
   - National DNC scrub (must fail closed for outbound)
   - state rules
   - local time 9am–8pm, or stricter by state (**lawyer check**)
2. Open with name, company and reason in the first sentence: "Hi, it's Mark from OROVA, I work with roofers in Seattle on following up Facebook leads…".
3. Diagnose before pitching (sales-intelligence skill): empty pipeline vs leads going cold.
4. One ask: a 15-minute call, or the presale interest form.
5. "Not interested" or "don't call" → log the opt-out immediately → suppression. Never call again.
6. Log the outcome in Nova (the events table), not in a second sheet.

## Out of scope / forbidden

- Any automated or AI-voice outbound dialling.
- Outbound email, LinkedIn automation, Google Maps scraping.
- Texting anyone who hasn't opted in.
- The Retell demo number in any script (ADR-0018).
