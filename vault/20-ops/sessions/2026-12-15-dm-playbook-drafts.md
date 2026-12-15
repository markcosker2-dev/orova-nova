---
name: 2026-12-15-dm-playbook-drafts
description: Nova's DM drafts (/opener, /followup, /comment) reworked from the DM playbook research; varied wording per trade and a playbook check on every draft
type: session
created: 2026-12-15
status: active
---

# Session: DM playbook drafts (2026-12-15)

Mark: "look up how to create a good DM to send and i want you to teach nova how
to send out these DMs". Status: **draft PR, not merged, not deployed** (merging
to `main` deploys; needs a fresh /backup and Mark's OK). Nova still only
drafts. Mark sends every DM by hand. No automatic sending was built.

## What the research said (full sources in the "OROVA DM playbook" Claude Doc)
- Short wins: about 50-70 words in cold email data (Reply.io); several
  questions cut replies. Asking about interest beats asking for a meeting (Gong).
- Instagram lets someone who doesn't follow you send one text message until
  the request is accepted (reported Aug 2023), so a follow-up may not arrive.
- Meta's official messaging tools only answer people who messaged first (24
  hour window). Cold DMs by a tool or bot break Meta's terms and risk the
  account. Verified on Meta's developer docs.

## What changed in code
- `app/core/dm_templates.py`: question banks for hvac, remodel, builder, pool,
  roofing and general (plumbing and electrical words map to general). The
  handle picks the wording (stable hash), so a batch of 5 doesn't repeat. About
  a third carry a light takeaway. `/opener` also shows one other angle.
- `review_draft()` checks every draft: signed, no link, phone or price, under
  60 words, one question, no "!", none of the banned pitch phrases.
- `/opener` refuses a detail with a link, phone number or price, warns when the
  detail is generic, warns at the 5-a-day cap, and reminds Mark to warm up.
- `/followup`: three lighter shapes, all with an opt-out, no "just bumping";
  refuses before the follow-up is due; notes the Instagram one-message limit.
- `DM_FOLLOWUP_AFTER_DAYS` 3 → 4 (the voice skill says 4-5 days).
- `/comment`: three shapes, no exclamation mark.

## Finder drafts
- After PR 280 merged, `new_shop_finder.dm_draft` (the "DM Ready" drafts)
  now uses `dm_templates.opener`: the licence or where Mark found them is the
  detail, the licence number picks the wording, and tests run `review_draft` on every shape.
