---
name: session-2026-12-15-pause-never-miss-a-job
description: 15 Dec. Mark paused Line 2 (Never-Miss-A-Job) to focus on lead gen. Its reels and LinkedIn posts went back to drafts, and Nova got one switch that hides Line 2
type: session
created: 2026-12-15
status: done
---

# Session: Pause Never-Miss-A-Job (2026-12-15)

## What changed

**Mark's decision (15 Dec):** "i want to remove the Never-Miss-A-Job for now and just focus on the lead gen part till we are able to grow more income". Line 2 is paused, not deleted, so it can come back.

**Scheduled posts moved back to drafts (15 Dec, about 15:17 UTC).** Media, captions and dates are unchanged.

| Where | Date (23:00 SGT IG/FB, 22:00 Manila LinkedIn) | Post | Keyword |
|---|---|---|---|
| Metricool IG + FB | Wed 16 Dec | The quote you never chased | TEXTS |
| Metricool IG + FB | Fri 18 Dec | Ask for the review today | TEXTS |
| Metricool IG + FB | Mon 21 Dec | Drafted for you, sent by you | SETUP |
| Buffer LinkedIn | Fri 18 Dec | Quote follow-up | TEXTS |
| Buffer LinkedIn | Mon 21 Dec | Review ask | TEXTS |
| Buffer LinkedIn | Wed 23 Dec | What I'm building OROVA to do | SETUP |

Still scheduled, because they are Line 1 (speed-to-lead and the LEAK calculator): Metricool 23 Dec (missed-call cost) and 26 Dec (the 9 PM quote request); Buffer 16 Dec (kitchen request), 28 Dec (LEAK) and 30 Dec (the 9 PM quote request). That leaves IG/FB with no post on 16, 18 or 21 Dec.

**Nova (this PR):**
- `knowledge/facts/company.json`: `pricing.never_miss_a_job.active` is `false`, with the reason. The prices stay.
- `app/skills/new_shop_finder.py`: `pitch_for` suggests Line 2 only while the switch is on. While it is off, very new shops get the Meta leads pitch with a note to check that they want more work and can fund ad spend, and the "pitch Never-Miss-A-Job instead" line is dropped. A missing or unreadable switch counts as off. This also stops the finder routing shops to the old "List B" (Line 2) list.
- `app/core/dashboard_today.py`: the dashboard lists Line 2 only while the switch is on.
- Tests cover both states of the switch.
- ADR-0026 and the Line 2 offer page carry a "paused" banner; active-context says OROVA sells Line 1 only.

## Why

Mark wants all effort on the service that brings income first. Pausing behind one switch keeps the pricing, docs and code so Line 2 can return without rebuilding it.

## Follow-ups

- [ ] Mark: OK to merge (merging redeploys Nova, so a /backup from the last 90 minutes first).
- [ ] To bring Line 2 back: Mark's OK, set `active` to `true`, and reschedule the six drafts above.
- [ ] Mark: decide whether to fill the empty IG/FB slots on 16, 18 and 21 Dec with Line 1 posts.
