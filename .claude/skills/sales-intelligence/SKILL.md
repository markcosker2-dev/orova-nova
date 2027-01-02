---
name: sales-intelligence
description: OROVA's sales craft layer for outreach to US home remodeling contractors and custom home builders (then pool builders and HVAC) — messages, call scripts, objection handling, follow-up cadence and message QA. Use when writing, reviewing or improving any outreach, handling an objection or reply, or tuning business_context.json / the Retell prompt. Triggers: "cold call", "call script", "outreach", "follow-up", "objection", "book a meeting", "sales script", "personalize", "QA this message".
---

# OROVA Sales Intelligence

**Who and what (ADR-0032, 2027-01-02):** US home remodeling contractors and
custom home builders first, equally; pool builders and HVAC second. One offer:
a managed Meta ads service that brings qualified homeowner leads, with lead
qualification, notification and reporting support. Not software, no packages,
no standalone AI caller. First contact is a hand-sent DM; no AI calls or cold
email are switched on.

> [!important] Sources of truth — do not contradict these
> - **Machine truth (what Nova sends):** `app/core/business_context.json`
>   (`email_rules`, `outreach`, `retell_pitch`, `value_propositions`, `services`, `icp`).
> - **Voice & cadence law:** `vault/hermesclaw-orova/playbook/outreach-voice.md`
>   and the rest of `vault/hermesclaw-orova/playbook/`.
> This skill is the *technique* layer on top of those. When they conflict with a
> reference here, the playbook/business_context win, and you fix the reference.

## The six non-negotiables (know these without loading anything)

1. **Sell the outcome, plainly:** homeowner enquiries for the jobs they want,
   checked against their rules. No "boost your sales" agency-speak.
2. **No proof means no claims** ([[0017-the-sample-is-the-proof]]). Show the
   work itself (sample ads and form). Never promise calls within minutes or
   booked appointments. **Get a yes in writing** before any AI ever calls
   anyone (`nova.py consent <id> dm|email`).
3. **The past is closed.** Zero past-client claims, names, numbers, or verticals.
   Never mention Mark's previous agency, any channel, ever. If asked "am I your
   first?", the answer is yes: OROVA has never signed a client (Mark, 24 Dec 2026).
4. **Cadence is a hard cap:** 1 email → up to 3 follow-ups (different days) → 1
   cold call → mark cold, never contact again. **Five touches, ever.** The
   break-up email must be true.
5. **Price is the price.** $1,500 a month for 3 months, then $2,000
   (`knowledge/facts/company.json`). No refunds, no discounts, no freebies, no
   fake urgency. **Nova never states a price** — Mark quotes it.
6. **Compliance:** business lines only (TCPA); the voice agent discloses AI when
   asked; ad spend / signing / publishing are always human-approved.

## Routing — load one reference only when the task needs it

| Task | Load |
|---|---|
| Write/review a cold email | `references/cold-email.md` |
| Write/review a call script (human or Retell) | `references/cold-calling.md` |
| Use the discovery questions well — talk ratio, root cause, crew branch, qualify-out (questions themselves: `business_context.json > discovery_questions`) | `references/discovery.md` |
| Handle a reply, objection, or hard question | `references/objection-handling.md` |
| Build/adjust the follow-up sequence or break-up | `references/follow-up-sequencing.md` |
| Score a message before it sends (the QA gate) | `references/qa-checklist.md` |
| Get the exact positioning / what we sell / forbidden language | `references/positioning.md` |
| Push changes into Nova/Retell, or wire A/B + learning | `references/integration.md` |

Keep outputs tight: a cold email is ≤75 words, a call opener is two sentences.
Personalize on **their** business first, ask second. When unsure, escalate — see
`vault/hermesclaw-orova/playbook/escalation.md`.
