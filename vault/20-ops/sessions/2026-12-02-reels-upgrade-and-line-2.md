---
name: session-2026-12-02-reels-upgrade-and-line-2
description: 30 Nov–2 Dec. Reel pipeline upgraded (Double Aha, humanizer, 5-still QA, retention), 6 Reels re-rendered and swapped into Metricool, LinkedIn post 3, DM batch 1 refreshed, and OROVA's second service line (Never-Miss-A-Job on Anthropic's Small Business plugin)
type: session
created: 2026-12-02
status: done
---

# Session: Reels upgrade and the second service line (30 Nov–2 Dec 2026)

Follows [[2026-11-30-social-launch]].

## What changed

**Reel pipeline (`.claude/skills/orova-reels`, merged in #242 on 30 Nov)**
- **Owner process, in order:** research what works, then 10 hooks scored down to 1–3, then a 9-part script, then humanize, then 5-still QA before the final render, then Metricool.
- **The script follows Mark's "Double Aha" framework:** hook, lock-in zone, body 1 (aha #1), rehook, body 2 (aha #2), rehook 2, optional body 3, optional closing, then a CTA with an aligned lead magnet. A Notion page for the framework was created in Mark's workspace.
- **Humanize pass:** `humanizer`, then `slopbeth`, then `ig-human/detect.py`. The target score is 60+, with no "isn't X, it's Y" lines.
- **Retention rules:**
  - a visual change every 2–4s;
  - 2–4 word captions (`caption_words: 4`);
  - the last frame loops back to the hook;
  - captions at `caption_y: 260` so they clear Instagram's top bar.
- **Vendored skills (all MIT, each with an ORIGIN note):** `humanizer`, `slopbeth`, `short-form-video`, `caption-animation`, `ig-reel`, `ig-viral`, `ig-human`, and the `*-sms` content-strategy skills.
  - Reviewed and **not** installed: video-shotcraft (overlaps Beatreel), Melvynx/video-agent-skills (the next step if Mark films himself), hallmark (web design), and jalaalrd/anti-ai-slop-writing (no licence).
- **Lead magnet:** `social/lead_magnet/OROVA_2-line_lead_reply_checklist.pdf`. Anyone who comments CHECKLIST gets a DM from Mark by hand.

**Reels 06–11**
- All six were rewritten in the 9-part structure, re-rendered with the retention rules, QA'd from stills, and committed.
- Metricool media was swapped on 30 Nov. Metricool now holds its own copies, so the posts don't depend on GitHub.
- Captions are unchanged.

| Posts at 23:00 UTC+8 (07:00 Seattle) | Reel | Status (checked 2 Dec, 13:10 UTC+8) |
|---|---|---|
| Wed 2 Dec | 11 Fix this first | Pending on IG + FB |
| Fri 4 Dec | 06 Seattle furnace season | Pending |
| Mon 7 Dec | 08 Bad leads or slow replies? | Pending |
| Wed 9 Dec | 07 AI calls and the FCC | Pending |
| Fri 11 Dec | 09 Before you drive out to quote | Pending |
| Mon 14 Dec | 10 Four places a lead goes missing | Pending |

**LinkedIn**
- **Post 3 published on 2 Dec via Composio** after Mark approved it and Claude reread it. It covers the reply-time test ("pull up your last 10 leads…"), uses a "still learning" tone, and asks people to comment CHECKLIST.
- The share URN is `urn:li:share:7533834753620496385`. It isn't live-verified, because the API can't read posts back.
- **Reels can't go to LinkedIn yet.** Composio's LinkedIn tool posts text and images only, and LinkedIn isn't connected in Metricool. Mark would connect LinkedIn in Metricool himself; Claude can then add it to the scheduled Reels, leaving 7 Dec off LinkedIn because it repeats post 3.

**DM batch 1 (Seattle HVAC)**
- The 5 DMs were rewritten for sending from 3 Dec. Each names Mark and OROVA, asks one question, and has a plain opt-out ("if you'd rather I didn't message, just say"). There's no price, no demo number and no pitch.
- The drafts stay out of git (prospect data).
- **Sources:** business directories found by web search, plus Washington licence and City of Seattle permit records. Nothing came from Facebook or Instagram. Mark sends by hand from his personal profile on Facebook or Instagram.

**Second service line: Never-Miss-A-Job** ([[0026-second-service-line-never-miss-a-job]], merged in #243)
- **Where it came from:** Mark planned it in a separate laptop session ("Claude for small businesses plan"). He then decided it's a separate service *under* OROVA: "OROVA is not just a lead gen agency".
- **What OROVA is now:** it helps home-service contractors stop losing jobs between "a homeowner wants work done" and "it's booked".
  - Line 1: Meta leads + fast follow-up ([[0025-founding-client-offer]]).
  - Line 2: Never-Miss-A-Job, which means every enquiry answered fast, quote follow-up and reviews.
- **Delivery: Anthropic's Small Business plugin** (`speed-to-lead`, `review-reputation`, `reactivate`, `crm-autopilot`, `call-list`, `social-content-engine`, `business-pulse`, set up with `smb-onboard`).
  - It runs in the client's own Claude account; the client pays for their subscription and tools.
  - It drafts, and the owner approves every send.
- **Prices (Mark kept the draft; canonical in `knowledge/facts/company.json` → `pricing.never_miss_a_job`):**
  - Starter $497 setup + $297/mo;
  - Growth $997 + $597/mo;
  - Pro $1,497 + $997/mo;
  - founding offer: Growth with no setup fee at $397/mo for 3 months, 3 slots.
- **Claude's calls (Mark: "do what's best"):**
  - No guarantee.
  - The name is kept.
  - The target is Seattle shops **not** running Meta ads, HVAC first. Shops running ads get Line 1, so no shop gets two pitches.
  - **Phone answering and missed-call texts are removed from the plans.** The plugin can't do them: its RingEx Chat connector only posts to a team chat.
- **Not adopted from the laptop plan:**
  - demo-number-first scripts (ADR-0018);
  - the "month 2 free" guarantee;
  - the 108-row Phoenix/Houston/Tampa list, which came from Google Maps (CLAUDE.md "Never");
  - the 30 calls / 50 messages a day target.

## Why

- **Retention:** the first Reels held one static card too long, and their captions sat under Instagram's top bar. The upgrades target watch-through, which drives reach.
- **The second line:** it fixes a cheaper, more common leak than "not enough leads", and it needs no ad spend. It gives shops that won't spend $2,000/mo on Meta something to buy. It reuses the existing pieces (extension-first rule) rather than adding a new system.

## Limits found

- **Anthropic's Small Business plugin doesn't answer calls or text missed callers.** It drafts replies to email, form and CRM enquiries.
- **Composio's LinkedIn tool can't post video**, and LinkedIn isn't connected in Metricool.
- **The laptop session ("Claude for small businesses plan", on Mark's machine) doesn't know OROVA's rules.** Its playbook file is only on the laptop, not in the repo.

## Follow-ups

- [ ] Mark: tonight (2 Dec, 23:00) the first Reel goes live. Reply to comments within the first hour, and DM the checklist PDF to anyone who comments CHECKLIST.
- [ ] Mark: send DM batch 1 by hand from 3 Dec, 5 a day at most, after the warm-up. Check each "detail" on the shop's page first.
- [ ] Mark: add a LinkedIn profile photo, publish the Tally form, and add a contact email to the offer page.
- [ ] Mark (optional): connect LinkedIn in Metricool so the Reels can post there too.
- [ ] Mark: if the laptop session keeps working on Line 2, tell it to follow ADR-0026.
- [ ] Mark: check what the client's own Claude plan costs before quoting an all-in Line 2 price.
- [ ] Claude: around 5 Dec, pull Metricool numbers (views, watch-through, comments) and report what's working.
- [ ] Claude: draft new LinkedIn About + offer-page text covering both service lines (Mark approves).
- [ ] Claude: build a Line 2 offer page and a list of Seattle HVAC shops not running Meta ads (licence/permit sources, not Google Maps), then Line 2 DMs (Mark approves each).
- [ ] Claude: DM batch 2 for Line 1 (Seattle plumbing or electrical); Reels after 14 Dec.

## Later on 2 Dec ("do all of it")

- **Scheduled (Mark approved):** Reels 12–14, the Never-Miss-A-Job set, on IG + FB for 16, 18 and 21 Dec. LinkedIn post 4, "What OROVA is now", is live (`urn:li:share:7533847621304557568`). The new lead magnet is `social/lead_magnet/OROVA_3_texts_that_win_jobs_back.pdf`, for anyone who comments TEXTS.
- **Line 2 offer page:** [[11-never-miss-a-job-offer]]. It has no prices; Mark quotes on the call.
- **Scope correction:** the Small Business plugin reads web forms and email, not Facebook Messenger. Facebook lead alerts are covered only when they arrive by email. Fixed in `knowledge/` and ADR-0026.
- **Client cost:** each client needs Claude Pro, about $20/mo per Anthropic's support page (checked 2 Dec).
- **Lists (outside git, prospect data), from Seattle trade permits for the last 90 days plus an active WA L&I licence:**
  - List A, leads batch 2: 8 HVAC shops with 15–49 permits.
  - List B, Never-Miss-A-Job: 8 smaller HVAC shops with 2–4 permits.
  - DMs are drafted. Mark checks the Meta Ad Library by hand to route each shop to the right list.
  - **Plumbing and electrical aren't reachable** from this environment: Seattle's electrical data sits behind a blocked catalog host, and the L&I register lists almost none.
- **Blocked or Mark-only:**
  - **Profile text:** no tool can edit LinkedIn, IG or FB profile text.
  - **Facebook Page post audit:** the Composio token is a user token, but the Page feed needs a Page token.
  - **Tally: done once Mark connected `tally_mcp`.** The 30 Nov form (`lar8Wp`) was never in the account, so a new one was built for both service lines and **published: https://tally.so/r/LDW0el**. It asks for name, business, area, trade, what would help most, and email, plus an explicit opt-in to be contacted; there's no phone field. Linked from [[11-never-miss-a-job-offer]].
  - **Sender email and postal address:** only Mark can choose these.
  - **DM sending:** Mark sends by hand.
  - **Running the plugin on OROVA's own inbox:** this happens in Mark's Claude app.
- **Check-ins set:** 3 Dec (did Reel 11 publish?) and 5 Dec (first Metricool numbers).
