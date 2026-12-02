---
name: orova-consent-suppression-spec
description: How OROVA captures and stores call/text consent, propagates opt-outs to Retell and Make, and scrubs DNC — built on Nova's existing gates. Every legal question flagged for a lawyer
type: doc
created: 2026-11-29
status: active
---

# Consent and suppression spec (SPEC ONLY)

> [!warning] Not legal advice. Every item marked ⚖️ needs review by a lawyer before any campaign. Verification labels: **verified** = primary source read; **unverified** = search summary, secondary or vendor source.

## Legal baseline

| Claim | Status |
|---|---|
| FCC Declaratory Ruling FCC 24-17 (CG Docket 23-362), adopted 2 Feb 2024, released 8 Feb 2024: AI technologies that generate human voices fall under the TCPA's "artificial or prerecorded voice" restriction and "require the prior express consent of the called party", absent an emergency or exemption | **verified** (ruling PDF, docs.fcc.gov, ¶2) |
| A "June 2026 FCC ruling" on AI voice consent | **Not found.** Searches found no such ruling; sources discuss only 24-17 and a pending AI-disclosure proposal. Treat as non-existent until a docs.fcc.gov or Federal Register cite is found ⚖️ |
| The 11th Circuit vacated the FCC's "one-to-one" consent rule on 24 Jan 2025 (*Insurance Marketing Coalition v. FCC*) | **unverified** (law-firm summaries, consistent) ⚖️ |
| Telemarketing (sales) calls with artificial voice need prior express **written** consent; informational calls need prior express consent | **unverified** ⚖️ |
| Business-to-business calls are largely exempt from the National DNC Registry, but many contractors list a personal cell as the business line | **unverified** (FTC pages returned 404) ⚖️ |
| State "mini-TCPA" laws (e.g. FL, OK, WA) add rules on hours, frequency and autodialers | **unverified** ⚖️ |
| A Meta lead-form submission, a public phone number, or a licence-registry listing is **not** consent to an AI call | OROVA policy (operating brief); legal basis ⚖️ |

## What Nova already has (verified in code, 29 Nov)

- `app/core/call_consent.py`:
  - `record_call_consent(phone, source, detail)` accepts only `VALID_CONSENT_SOURCES`: `ig_dm_reply`, `inbound_call`, `web_form`, `email_reply`, `manual`.
  - `ai_call_allowed()` combines consent, line type and jurisdiction (`AI_CALL_ALLOWED_STATES`).
  - The gate sits inside `outbound_dialer.trigger_retell_call` and fails closed.
- `app/core/dnc.py`: `is_suppressed` and `add_suppression` hold the manual opt-out list (fail-closed). `is_dnc_registered` is the National DNC scrub.
  - **Gap:** it **fails open** and is **unconfigured** (no `DNC_SCRUB_URL` on the $0 tier).
- `/api/retell/webhook`: an opt-out heard on a call calls `add_suppression(..., "opt-out on call")`.
- `CALLS_AUTOPILOT=0` and outreach paused.

## 1. Consent capture

| Channel | Consent captured how | Stored |
|---|---|---|
| Meta lead form (client campaigns) | A separate, unticked checkbox naming the business and saying calls/texts **may use automated or AI voice**, with an opt-out statement. The Meta form's custom disclaimer + custom question ⚖️ | Form ID, timestamp, checkbox text version, IP if available → `record_call_consent(source="web_form", detail=<form id + text version>)` |
| Presale interest form (Tally) | The checkbox in `presale-offer-2026-11-29.md` §3 (human calls only) | Same, `source="web_form"` |
| IG DM | The prospect writes that they agree to a call; Mark records verbatim text | `source="ig_dm_reply"`, detail = message text + timestamp |
| Inbound call | The call itself; consent covers that call only | `source="inbound_call"` |
| Verbal on a manual call | Only for a follow-up *human* call; not valid for AI voice ⚖️ | `source="manual"`, detail = date/time + what was said |

Rules:
- Store the **exact consent text version** shown, so it can be produced later.
- Consent is per business **and** per channel.
- Consent is never inferred or bulk-imported.

## 2. Opt-out propagation (one suppression list, every channel reads it)

**Canonical owner:** `dnc.add_suppression` (single source of truth). Every other system is a projection.

```
opt-out heard/typed ──► Nova add_suppression(phone, reason, source, ts)
   │                      │
   │                      ├─► Retell: before any call, the dialler gate reads is_suppressed (exists)
   │                      ├─► Make: webhook "suppression.added" → mark row in Sheet projection + stop scenario for that lead
   │                      └─► IG DM agent / any texting: reads is_suppressed before every message
   ▼
Retell webhook (call analysis says "stop"/"don't call") ──► same add_suppression (exists)
Text reply STOP/UNSUBSCRIBE/QUIT/END/CANCEL ──► add_suppression (to build if texting launches)
```

- Honour opt-outs immediately. Timing requirements, including FCC revocation rules, are **unverified** ⚖️. The 2 Dec research cites a revised FCC revocation rule ("FCC 26-67", effective 25 Nov 2026): opt-outs honoured within 10 business days, and conversational AI agents must catch **spoken** opt-outs unless an exclusive opt-out method is designated and disclosed. Not checked against the FCC's own text. Immediate handling meets it either way. See [[04-speed-to-lead-flow]].
- **Never delete** a suppression entry. Re-opt-in needs fresh written consent.
- Make must **never** be a second writer. It only reads or receives Nova's event.

## 3. DNC scrubbing

1. **Internal list:** `is_suppressed`, fail-closed (exists).
2. **National DNC Registry:** needs an FTC registry subscription (SAN) or a scrub provider. **This costs money (approval needed)** and changes `is_dnc_registered` to **fail closed for outbound**. Re-scrub every ≤31 days (code comment says safe-harbour cadence; **unverified** ⚖️).
3. **State DNC lists** where they exist ⚖️.
4. **Wireless/line type:** `record_line_type` already exists. A cell number + AI voice requires consent regardless.

## 4. Release gate (must all be true before a campaign)

- [ ] Lawyer has reviewed the ⚖️ items.
- [ ] National DNC scrub configured and fail-closed for outbound.
- [ ] Consent text versions stored.
- [ ] Opt-out path tested end to end (a test number added → blocked in Retell, Make and DM).
- [ ] Mark approves the specific campaign.
