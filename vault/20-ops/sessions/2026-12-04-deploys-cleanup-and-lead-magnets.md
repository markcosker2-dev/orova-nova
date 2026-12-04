---
name: session-2026-12-04-deploys-cleanup-and-lead-magnets
description: 4 Dec. Security upgrade confirmed live; call re-dial fix, dry-run harness, Maps-scrape removal, Make removal, ADR-0028 and reel lessons merged; DM skill fixed; first DM pack; Agent Reach rejected; missed-leads calculator drafted; new deploy rule
type: session
created: 2026-12-04
status: done
---

# Session: deploys, cleanup and lead magnets (4 Dec 2026)

Follows [[2026-12-02-reels-upgrade-and-line-2]]. Program state: [[PROGRESS]], [[CHANGELOG]], [[AUDIT]].

## What changed

**Production (all merged to `main` on 4 Dec with Mark's OK, so deployed)**
- **Security upgrade confirmed live.** `/health` read 4 Dec 07:56 UTC showed build `77fa2d3`, which includes the fastapi 0.165 / starlette 1.10 web stack (0 known vulns). Read through the built-in browser on Mark's computer, since this cloud environment gets a proxy 403 on Render.
- **#252: call lanes claim a lead before dialling** ([[AUDIT]] A2). Both call lanes compare-and-swap the lead to `Calling` first, so a crash can't re-dial it. Unknown outcomes go to `Call Outcome Unknown` for a person to review. Merged and deployed 4 Dec. `CALLS_AUTOPILOT` stays 0.
- **#254: one-command setup and dry-run harness.** `scripts/setup.sh` and `scripts/run_dry.sh` run every scheduled lane against a temp DB with the network blocked: 0 prospect sends. The harness found the hunt lane's fallback that **scraped Google Maps HTML**; that code is removed.
- **#255: Make removed.** Mark, 4 Dec: Make is no longer needed. Metricool handles Instagram and Facebook. The Retell → Make CRM forward is gone from `app/main.py`. Optional for Mark: delete `MAKE_CRM_WEBHOOK_URL` in Render.
- **#251: vault notes** (Make retired, state re-checked).
- **#253: [[0028-declare-housing-special-ad-category-when-in-doubt]].** Client repair/remodel ads declare Meta's Housing category by default when in doubt.
- **#256: reel lessons.** `.claude/skills/orova-reels/reference-reels.md`, lessons from a 50M-view LinkedIn reel.

**Outreach and social**
- **DM skill rewritten** (`orova-dm-outreach-voice`, a claude.ai account skill, not in git): no demo number (ADR-0018), one detail + one question + "— Mark, OROVA", one CRM. Mark saved it.
- **The fabricated "47 calls" Instagram post is archived** (Mark, by hand). This closes the honesty item from [[2026-11-26-instagram-queue-audit]].
- **First DM pack:** 5 Seattle HVAC DMs plus profile notes are in the project's shared files (`dms/`), not in git, since they hold prospect details. Mark sends by hand, max 5 a day.
- **Daily engagement check, 7:47 PM SGT:** Mark pastes the handles of people who commented (e.g. CHECKLIST, LEAK); Claude drafts the replies and Mark sends them.

**Lead magnet: missed-leads calculator (#257, merged 4 Dec with Mark's OK)**
- Interactive page, a printable worksheet and a PDF; keyword **LEAK** on a Reel, Mark DMs it. No outside stats, starting values labelled as placeholders, revenue plus a half-case line, no prices, no demo number.
- A private Claude page of the calculator exists (not shared yet). Sharing it is Mark's call.

**Evaluated and rejected: Agent Reach.** Its social channels work by reusing logged-in browser cookies for platforms like Instagram, LinkedIn and X. That is against those platforms' terms and the CLAUDE.md "Never" list, so it is not installed.

## Why
- The A2 fix and the Maps removal had to land before `CALLS_AUTOPILOT` could ever be turned on.
- Make cost attention and had expired connections; Metricool already covers IG/FB.
- The archived post and the DM skill fix keep the public footprint honest.

## New work rule (Mark, 4 Dec)
**Every deploy needs Mark's own OK, plus a fresh Drive backup (`nova_backup_*.db`) checked first.** A relayed or delegated approval doesn't count. Render's free disk is ephemeral, so a redeploy can wipe the DB.

## Nova Telegram desk (Mark picked, 4 Dec; #259 merged + live-verified build 2fd3c07, 12:48 UTC)
- Daily brief moved from 17:00 UTC (1 AM for Mark) to 08:00 in `company.operator_timezone`, now a to-do list: DMs to send, follow-ups due, 7:47 PM check, `/focus`, safety line. Plus a 7:47 PM reminder.
- `/dm @handle`, `/reply @handle [stop]`, `/dms` log hand-sent DMs as events (5/day warning, one follow-up after 3 days, a "no" is final). `/kill`, `/resume yes`, `/brief`.
- Nova runs with no Claude subscription (Render free + free Groq/Gemini/OpenRouter). #260 adds fixed `/opener`, `/followup`, `/comment` drafts (no AI, no demo number; LEAK sends the worksheet PDF until the calculator is public).

- Round 3 ("make it a 10", Mark 4 Dec): `/selftest` (read-only check of every command), short links `/get/checklist|texts|leak` served by Nova (PDFs copied into the Docker image), Sunday 19:00 scorecard, "back online" note on each boot saying whether the DB came back from Drive or started empty. Owner reports now send as plain text (a `_` in a handle broke Telegram Markdown). Under the kill switch the brief/reminder/scorecard also stop (dry-run invariant: only backup runs). Keep-awake ping and AI-down fallback already existed. Later, only with Mark's OK: read IG/FB comments via Meta's Graph API.

## Follow-ups
- [ ] TCPA lawyer review before client #1 (no cold calls until DNC is cleared).
- [ ] Render the LEAK reel through the orova-reels pipeline.
- [ ] Decide on sharing the calculator link (the private Claude page). #257 merged 4 Dec.
- [ ] Lists A/B for the DM experiments.
- [ ] Optional: delete `MAKE_CRM_WEBHOOK_URL` in Render.
- [ ] Reply lane tries to create an AgentMail inbox every 5 minutes when it can't list them (harness finding 2).
- [ ] 5 Dec: pull the first Metricool numbers.
