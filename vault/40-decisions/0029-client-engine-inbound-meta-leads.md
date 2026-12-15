---
name: 0029-client-engine-inbound-meta-leads
description: Client Engine v1 takes a client's Meta leads in, rates them, readies the first reply, tracks booking and reports, in its own lane and without sending anything
type: decision
created: 2026-12-15
status: active
tags: [adr, client-engine, meta-ads, compliance, proposed]
---

# ADR-0029: Client Engine v1 for inbound client Meta leads

**Status:** Proposed, waiting on Mark's review of the draft PR · **Date:** 2026-12-15 · **Asked by:** Mark ("now help me run this", 15 Dec, on the finding that Nova finds prospects for OROVA but nothing handles a client's own leads)

## Context

Nova finds and works OROVA's own prospects. The service OROVA sells is the
other side: a client's Meta lead comes in, gets a fast first reply, gets rated,
gets booked, and the client sees a report. None of that existed in code. The
rules for it already exist in the vault and this build follows them:
[[03-consent-suppression-spec]], [[04-speed-to-lead-flow]] (HOT = in area,
starting within 30 days, budget fits) and [[09-first-client-delivery]] (client
#1 runs with no automated texting; the first reply is sent by hand from the
client's phone; consent box optional and unticked, naming the client; weekly
report with denominators; client leads never pooled).

## Decision

Add `app/client_engine/`, a new package, because no existing abstraction fits:
the `leads` table and the `events` log are OROVA's own prospect lane, and
CLAUDE.md says the two lanes stay separate. Meta's Lead Ads Terms also forbid
pooling one client's leads with other data.

- **Intake:** `POST /api/meta/leadgen/webhook` checks Meta's signature
  (fails closed without `META_APP_SECRET`), answers at once, then fetches the
  answers with that Page's token (`META_PAGE_TOKEN_<page id>`, env only, never
  stored). Unknown Pages are ignored. A repeat delivery is a no-op
  (`meta:<leadgen_id>` is unique). A lead copied from Leads Center can be
  entered by hand through the dashboard API.
- **Storage:** new `client_leads` table, plus one `engine_config` column on
  `clients` for the client's settings (Page, service ZIPs, job types, budget
  floor, contact hours, consent box key and wording version).
- **Rating:** deterministic rules from the 04 spec. No LLM.
- **First reply:** drafted in the client's name with an opt-out line, ready in
  under a second, and sent to the owner's alert channel. **Nothing sends it
  automatically in v1.** The automatic path exists but needs, all at once: a
  registered channel (none are), the lead's ticked consent box, the client's
  local contact hours (clamped to 8 AM to 9 PM), the global opt-out list, and
  the existing approval gate (`REPLIES_AUTOPILOT=0`). Any failure falls back to
  "send by hand".
- **Stages:** replied, booked, outcome (attended, no-show, sold, lost, not a
  fit) and opt-out are recorded by a person. An opt-out also goes on the global
  suppression list, so no lane can contact that number again.
- **Report:** per client, any window, counts always shown with their
  denominator, booked and attended never inferred, spend only when entered.
- **Demo:** the full flow on fictional sample data in an in-memory database,
  stamped DEMO everywhere (`/api/client-engine/demo`,
  `scripts/client_engine_demo.py`).

## Consequences

- OROVA can show a prospect the whole flow today without real leads, and can
  run client #1 by hand from the dashboard API while Meta access is set up.
- Going live needs Mark's yes and setup only he can do: a Meta app with Lead
  Ads access, its secret and verify token in Render, a Page token per client,
  and the webhook subscription. Merging also deploys.
- Still not built: calendar booking (the slot is recorded, not booked), a
  dashboard screen, client-facing alerts (alerts go to OROVA's Telegram), and
  any automated channel. Adding SMS or AI calling for clients needs its own
  decision: spend, 10DLC registration, consent wording review.
- Graph API version defaults to v24.0 and is overridable with
  `META_GRAPH_VERSION`; check it against Meta's current version before go-live.
