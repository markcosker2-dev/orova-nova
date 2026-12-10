---
name: 2026-12-10-new-shop-finder
description: Nova learns the 10 Dec new-licence lead method (daily 5 new-shop leads with drafts on Telegram)
type: session
created: 2026-12-10
status: active
---

# New-shop lead finder for Nova (10 Dec 2026)

**Ask (Mark, 10 Dec):** have the Telegram Nova agent find leads the way a
Claude thread did by hand that day, with improvements. Plan approved by Mark
in the project thread before building.

**What shipped (PR #267, merged + deployed 10 Dec):** `app/skills/new_shop_finder.py`.
- WA L&I licences (`m8qx-ubtq`), Seattle metro, roofing / HVAC / remodel,
  two windows: licensed in the last ~3 months, and 6-18 months ago.
- Drops apartment addresses (solo operators) and firms with more than 4
  principals (`NEW_SHOP_MAX_PRINCIPALS`).
- Website via `website_resolver` (licence phone must be on the page), then
  IG/FB and a self-published email (own domain or a free mailbox printed on
  the site). No contact → dropped, not re-checked for 30 days.
- Dedupe against stored leads (name, phone, stored IG) and the DM log.
- Max 5 a day, stored as status `DM Ready` (never `New`, so no call lane can
  pick them up). Notes carry the L&I verify link, IG/FB, pitch and window.
- Lane 2b `new_shop_job` at 07:30 Mark's time; the 08:00 brief counts them.
- Telegram: `/leads` lists today's picks, `/contact <id>` shows the card with
  fixed DM + email drafts, `/sent <id>` and `/replied <id>` log events and set
  status; `/dm @handle` also marks a matching lead Sent.
- Email drafts include sender identity, opt-out and `OROVA_POSTAL_ADDRESS`
  (env; a loud placeholder until Mark sets it).
- Kill switch: `NEW_SHOP_FINDER_ENABLED=0`.

**Known limits:** no web search at $0, so website discovery is domain
guessing (+ SerpAPI only if its key is set). Expect 1-3 usable a day, not 5.
Meta Ad Library stays a manual check. BBB/Yelp/Angi not used. The coordinator
moved the 10 Dec manual leads to "Outreach" tabs in the OROVA CRM sheet; the
finder does not write those tabs yet (follow-up if Mark wants it).

**Verified:** 16 new tests; full suite 1951 passed (the one failure, a
hard-coded semaphore, was fixed and re-run); knowledge + secrets gates OK;
`run_dry.sh` PASS (new lane runs, blocked from data.wa.gov in the dry run, and
skips under the kill switch). Not live-verified.
CodeQL then flagged clear-text logging of the registry phone in `website_resolver` (the evidence string names it); the two log lines no longer include it. CI green on the PR after that.

**Follow-up (Mark, 10 Dec: "does it add the lead into the sheet automatically?"):**
new picks are appended to the OROVA CRM "Outreach Ready" tab, mapped by the tab's
own header names (Company, Trade, City, Socials, Best channel, Recommended pitch,
Draft first message, Status "Not sent", L&I source, Instagram...). The finder
dedupes against all three Outreach tabs (company name, ignoring case, punctuation
and LLC/Inc). `/sent`, `/replied` and a matching `/dm @handle` set Status to
Sent / Replied there. Never writes "Leads" or rewrites these tabs' headers.
Uses Nova's existing Sheets service account; switch off with
`OUTREACH_SHEET_SYNC_ENABLED=0`. A Sheets failure never blocks the pick.
No-contact rows are not written to "Outreach Needs contact" (it would add
dozens a day). Tests: 20 in the file (4 new for the sheet), full suite 1,973 passed, run_dry PASS. PR #273.

**Deployed and live-verified 10 Dec 14:37 UTC:** Mark said "do whats best and deploy"; Drive backup `nova_backup_20261210T142602Z.db` checked first; PR #267 squash-merged as `1eb84b9`. `/health`: Operational, build `1eb84b9a07a1`, db ok, backup restore verified 14:35:17 UTC, not degraded. Telegram /help shows the new commands. First real run: 07:30 SGT 11 Dec.

**Sheet sync deployed and live-verified 10 Dec 18:35 UTC:** Mark chose "deploy when green"; Drive backup 17:35 UTC and /health (not degraded) checked first; PR #273 squash-merged as `c102137`. `/health`: Operational, build `c102137cbaa8`, db ok, restore verified 18:29:25 UTC. First sheet rows expected from the 07:30 SGT run on 11 Dec.
