---
name: 2026-12-22-nova-lead-rating-fix
description: Fixes to Nova's client-lead rating and draft replies found by the 22 Dec ads test
type: session
created: 2026-12-22
status: active
---

# 22 Dec 2026: Nova lead rating fixed

The faults from [[2026-12-22-ads-test]], confirmed in `app/client_engine/` and fixed with tests. Mark asked for it on 22 Dec.

- **Renters:** "No, I rent" was rated hot. Any renter answer is now read as not the homeowner. An answer Nova can't read ("My parents do") is never hot; the alert says to check.
- **"Other" / "Something else":** was cold. Now warm, with "ask what they need".
- **Starting in 3 to 6 months or later:** still rated cold (hot window unchanged, 3 months), but the draft now asks about timing instead of saying we can't take the job.
- **Form wording:** the questions in OROVA's sample form are read without a field map. A client's other custom questions still need one.
- Meta Graph API default moved from v24.0 to v27.0. Not tested against Meta: no client Page is connected.

Full suite: 2,243 passed, 1 skipped. Same PR carries the reel comment sheets (PR 309) and the reel schedule note (PR 311), so there is one redeploy.
