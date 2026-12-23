---
name: orova-speed-to-lead-flow
description: Speed-to-lead flow for INBOUND leads (a client's Meta lead form) — timing, first contact, human handoff — with every speed claim sourced and labelled
type: doc
created: 2026-11-29
status: active
---

# Speed-to-lead flow for inbound leads (SPEC ONLY)

Scope: leads who **filled in a contractor client's Meta lead form**, where the form captured consent for calls/texts (`03-consent-suppression-spec.md` §1). This is OROVA's client-delivery lane, kept separate from OROVA's own prospecting (CLAUDE.md engineering rules).

## Why speed: sources and labels

| Claim | Source | Label |
|---|---|---|
| Firms that contacted a lead within an hour were about **7× more likely to qualify** it than those that waited longer; study of ~1.25M leads across ~2,241 US firms; 23% never responded | Oldroyd, McElheran & Elkington, "The Short Life of Online Sales Leads", *Harvard Business Review*, Mar 2011 | **unverified** (hbr.org was blocked; figures from consistent secondary summaries) |
| Calling within **5 minutes vs 30 minutes** makes a lead ~**100× more likely** to be contacted | Lead Response Management study (Oldroyd / InsideSales.com, ~2007) | **unverified, vendor-originated** (InsideSales is a sales-software vendor) |
| Contractors see "30–50% more booked estimates" after AI lead response | Vendor marketing pages (search, 29 Nov) | **vendor marketing; do not use** |
| Meta leads are lower-intent than phone calls or Google LSA leads | MediaBloom and SuperDupr agency pages | **vendor marketing** |

**Design consequence:** the flow aims for a first touch within **5 minutes** during business hours. That target is a design choice, supported directionally by the sources above. It is **not** a promised result, and no outcome claim from it goes into OROVA copy.

## Flow

```
Meta lead form submitted (consent checkbox captured)
  │  Make webhook → Nova (lead stored, consent recorded, is_suppressed checked)
  ▼
T+0–60s   Text #1 (only if text consent is ticked; A2P 10DLC registered first — unverified requirement ⚖️):
          "Hi {first}, this is {Contractor} — got your request about {job}. Is now a good time for a quick call? Reply STOP to opt out."
T+0–5min  Business hours → call:
          • Option A (default): contractor's office/owner gets an instant alert and calls.
          • Option B: Retell AI qualification call, ONLY if the form consent explicitly covered AI/automated voice ⚖️.
            Opening discloses it's an automated assistant for {Contractor} (disclosure rule proposed, unverified ⚖️).
          Outside hours → text only: "We'll call you at {next opening}." No calls outside allowed hours.
T+5–30min No answer → voicemail (human) or one follow-up text. Max 2 attempts day 1, then 1/day for 2 days, then stop.
  ▼
Qualify (3–4 questions): job type · in the service area (ask the address by phone, never on a Housing ad form) · timing · budget band · decision-maker
  ▼
Handoff to a human:
  • HOT (in area, timing ≤30 days, budget fits) → warm transfer, or book on the contractor's calendar + instant alert with a summary
  • WARM → booked callback; contractor alerted
  • NOT A FIT → polite close, tagged; no further contact
  • "stop"/"not interested" at any point → add_suppression immediately (exists for Retell)
```

## Measured per client (no targets promised)

- Median time to first touch.
- Contact rate.
- Qualified rate.
- Booked estimates.
- Cost per booked estimate.
- Opt-out rate.
- Logged in Nova's events table; the Sheet is only a projection.

## Must be true before it runs for any client

- [ ] Client contract states who the caller of record is.
- [ ] Consent text approved ⚖️.
- [ ] A2P 10DLC registration for texting ⚖️.
- [ ] **Locked opening line:** the contractor's registered business name, that the caller is an AI assistant, and why it's calling. Example: "Hi, this is an AI assistant calling for [Business] about the quote request you sent today."
- [ ] **Locked closing:** a callback number and how to opt out.
- [ ] **Spoken opt-out detection:** "stop calling", "take me off your list", "don't call me" and similar end the call politely and write to the suppression list at once. (The 2 Dec research says an FCC revocation rule taking effect 25 Nov 2026 requires catching spoken opt-outs and honouring them within 10 business days. **Unverified ⚖️.** OROVA honours them immediately anyway.)
- [ ] **Recording notice** at the start if calls are recorded. Washington and California require all-party consent to record.
- [ ] Calls only within the state's allowed calling hours, in the lead's time zone.
- [ ] **Handoff to a person** for any price, discount, scheduling exception, complaint or legal question. The agent never quotes or agrees to a price.
- [ ] **No AI calls to cold prospects, ever.** That includes contractors OROVA is prospecting. AI calls go only to leads who ticked the seller-named consent box ([[09-first-client-delivery]]).
- [ ] A TCPA lawyer has reviewed the consent text and the script once ⚖️.
- [ ] Opt-out tested end to end.
- [ ] Mark approves the campaign.
