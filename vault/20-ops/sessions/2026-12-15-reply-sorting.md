---
name: 2026-12-15-reply-sorting
description: Nova's /sort command tags a prospect's pasted DM reply, drafts Mark's answer in the DM playbook voice on free models, and logs the reply
type: session
created: 2026-12-15
status: active
---

# Session: reply sorting (2026-12-15)

Part of "make Nova run OROVA's work without Claude". Status: **draft PR, not
merged, not deployed** (merging deploys; needs a fresh /backup and Mark's OK).
Nova still only drafts. Mark sends every DM by hand.

## What /sort does
- `/sort @handle their reply` (or `/sort 12 ...` for a new-shop lead number,
  or `/sort their reply` to draft without logging).
- Tags the reply: interested, question, not now or no.
  - An explicit opt-out ("stop", "not interested", "remove me", a bare "no")
    is decided by fixed rules before any AI call, so a no can't be argued into
    a yes.
  - Otherwise the free models (UnifiedAIClient) tag it. If they are down,
    keyword rules guess, and the tag says it's a guess.
- Drafts Mark's answer from the DM playbook bank (interested: offer a 15 min
  call; not now: ask to check back; no: one polite close; "who is this": the
  playbook intro; price: "depends, let's go through it on a call").
  For other questions the AI drafts an answer, which must pass
  `dm_templates.review_draft` (signed, no link, phone or price, no pitch
  phrases, under 60 words) or the fixed draft is used.
- Logs the reply on the DM log: `dm_declined` for no (off follow-ups for good),
  `dm_reply` otherwise, with the tag. The same reply isn't logged twice.
- If the handle matches a new-shop lead's IG (or the lead number is given), the
  lead is marked Replied or Not interested, and the Outreach Ready sheet row is
  updated the same way /sent and /replied do.

## Files
- `app/core/reply_sort.py` (new), `tests/test_reply_sort.py` (new).
- `app/main.py`: Telegram intercept next to /dm and /sent.
- `app/core/router.py`: help line.
- The finder files (`new_shop_finder.py`, `sheets_sync.py`) are only imported,
  not changed, because open PRs 275 and 277 change them.
