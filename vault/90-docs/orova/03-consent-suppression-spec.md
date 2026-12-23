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

## What Nova already has (verified in code, 29 Nov; consent gate updated 23 Dec, live once its PR merges)

- `app/core/call_consent.py`:
  - `record_call_consent(phone, source, detail)` accepts only `VALID_CONSENT_SOURCES`: `ig_dm_reply`, `web_form`, `email_reply`, `manual`. Only the two written ones, `ig_dm_reply` and `email_reply`, let the AI voice call; the others cover a call from a person.
  - `ai_call_allowed(phone, state, client_id)` combines consent, line type and jurisdiction (`AI_CALL_ALLOWED_STATES`). When the lead's state and the area code disagree, both must be cleared.
  - **A client's lead** (`client_id` above 0) needs a tick on *that client's* form, with the wording version stored (`client_leads.consent_json`). It never covers another client or OROVA, and it is needed on any line type.
  - **Landlines** skip consent only when someone confirmed the line is a business (`record_line_type(..., is_business=True)`).
  - If a boot failed to restore the backup, automated calls and emails are refused: opt-outs exist only in that backup.
  - The gate sits inside `outbound_dialer.trigger_retell_call` and fails closed.
- `app/core/dnc.py`: `is_suppressed` and `add_suppression` hold the manual opt-out list (fail-closed). `is_dnc_registered` is the National DNC scrub.
  - **Gap:** it **fails open** and is **unconfigured** (no `DNC_SCRUB_URL` on the $0 tier).
- `/api/retell/webhook`: an opt-out heard on a call calls `add_suppression(..., "opt-out on call")`.
- `CALLS_AUTOPILOT=0` and outreach paused.

## 1. Consent capture

| Channel | Consent captured how | Stored |
|---|---|---|
| Meta lead form (client campaigns) | A separate, unticked checkbox naming the business and saying calls/texts **may use automated or AI voice**, with an opt-out statement. The Meta form's custom disclaimer + custom question ⚖️ | Form ID, timestamp, checkbox text version, IP if available → the client's lead row (`client_leads.consent_json`), never OROVA's own consent list |
| Presale interest form (Tally) | The checkbox in `presale-offer-2026-11-29.md` §3 (human calls only) | Same, `source="web_form"` |
| IG DM | The prospect writes that they agree to a call; Mark records verbatim text | `source="ig_dm_reply"`, detail = message text + timestamp |
| Inbound call | The call itself; consent covers that call only | Not stored: it gives no permission to call back with AI |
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

- Honour opt-outs immediately. FCC 26-67 (47 CFR 64.1200(a)(10)-(12), in force since 25 Nov 2026) allows up to 10 business days. Checked against the FCC text on 22 Dec 2026: it is a general opt-out rule and does not mention conversational AI agents, as this note used to say ⚖️. Immediate handling meets it either way. See [[04-speed-to-lead-flow]].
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
