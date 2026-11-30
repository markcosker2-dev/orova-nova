---
name: session-2026-11-30-social-launch
description: Social launch, 29–30 Nov. Reel skill installed, 6 Reels scheduled (IG + FB), LinkedIn profile + banner + 2 posts, publishing-tool rule, old Make IG publisher off
type: session
created: 2026-11-30
status: done
---

# Session: social launch (29–30 Nov 2026)

## What changed

**Reel-making skill**
- Vendored **Beatreel** (anand-reddi/Beatreel, MIT, sha d495cd6) as `.claude/skills/beatreel`. It makes 9:16 explainer Reels with an offline AI voice (Kokoro), word-synced captions and animated scenes, at $0.
- OROVA's rules are in its `ORIGIN.md`:
  - only sourced facts;
  - the AI label is always on;
  - drafts first;
  - Mark approves.
- Six fixed-argv `subprocess` calls carry `# noqa: S603` so the security lint passes (PR #233).
- How to use it:
  - `beatreel board <script.json>` voices the script and renders a frames sheet.
  - `beatreel make <script.json>` renders the mp4.

**Reels made and scheduled.** All go to Instagram and Facebook via Metricool at 23:00 SGT (07:00 Seattle), AI label on. Scripts and renders are in `social/reel_0X_*`.

| Date | Reel | Fact used |
|---|---|---|
| 2 Dec | 04 "Where your leads stall" (existing video; caption changed to "contractors" on 29 Nov) | none |
| 4 Dec | 06 Seattle furnace season | City of Seattle trade permits: 2,029 furnace + 1,450 refrigeration, 31 Aug – 29 Nov 2026 (**verified**). "Refrigeration (incl. heat pumps)" in the caption is an **inference**, not a verified figure |
| 7 Dec | 08 The 8:40pm enquiry | none |
| 9 Dec | 07 AI calls and the FCC | FCC 24-17 (**verified**, primary source) |
| 11 Dec | 09 Four questions before you drive out to quote | none |
| 14 Dec | 10 Four places a lead goes missing (DM MAP) | none |

Reel 04's video still says "For builders" on screen; the other Reels speak to HVAC and roofing (the first test cells). Nothing is scheduled after 14 Dec.

**LinkedIn (Mark's personal profile)**
- **Banner:** `social/linkedin/orova_linkedin_banner_1584x396.png` (PR #235). It uses the real wordmark inverted to white, says "Fast follow-up for home-service contractors" with HVAC · Roofing · Plumbing · Electrical · Remodeling underneath, and shows a lead path from lead in to booked.
- **Profile copy, final:** headline, About and the Experience "Highlights" all name the five trades, not just roofing and HVAC. Mark corrected this on 29 Nov: OROVA serves all residential trades (ADR-0024), and roofing and HVAC are only the first test cells. Current copy is in [[05-linkedin-account-build]].
- **Posts published via Composio (29 Nov, Mark approved each):**
  1. the intro post ("new, no case studies yet");
  2. the FCC consent post, rewritten in a "still learning" tone at Mark's request. He felt "Not legal advice, check with a lawyer" sounded like a know-it-all.
- **Problem found 30 Nov:** LinkedIn made a second-language profile version that is now primary, with the headline auto-filled from an old job title. The OROVA headline sits on the other language version. Mark is fixing the primary version and may delete the extra one.

**Publishing-tool rule (Mark, 29 Nov).** Recorded in [[08-social-growth-plan]], PR #236.
- Instagram and Facebook go through Metricool only.
- LinkedIn goes through Composio only.
- Every post still needs Mark's yes.

**Make.** The old "OROVA | IG Publisher — Sheets queue" scenario was deactivated on 29 Nov (Mark approved), so only one publisher runs. "OROVA|Nova CRM" stays on; it writes CRM rows and doesn't post.

## Status of each item (as of 30 Nov)

| Item | Status |
|---|---|
| Beatreel skill + Reels 06–10 | committed → merged (PRs #233, #234) → deployed (docs/assets only, no app change); not live-verified on Render |
| 6 Reels in Metricool | scheduled (status "Pending", re-read via Metricool API 29 Nov); not yet published |
| LinkedIn banner + publishing-rule docs | committed → merged (PRs #235, #236) |
| LinkedIn posts 1 and 2 | published (API success 29 Nov); **not live-verified** (reading posts back returns 403). Mark to check on his profile |
| LinkedIn profile copy | pasted by Mark; primary-language headline still wrong on 30 Nov (read via API) |
| Make IG publisher off | deactivated 29 Nov (Make API confirmed) |

## Why

The goal is a credible public footprint before the DMs start. A contractor who gets Mark's DM and clicks through should find honest, useful posts: no invented results, no price, no demo number.

## Limits found

- **The LinkedIn API (Composio) can publish posts and upload images.** It **cannot** edit the headline, About, Experience or banner, and can't read posts back (403). Mark edits the profile by hand.
- **Metricool can't edit Facebook Page details** (About etc.), so Mark does those by hand.
- **Trial Reels need about 1,000 followers** (vendor claim, unverified). The account has about 170, so all posts are normal Reels for now.

## Follow-ups

- [ ] Mark: fix the English LinkedIn version (headline, About, OROVA role), add a profile photo, and end the old roles if they're finished.
- [ ] Mark: warm up the first 5 Seattle HVAC shops (follow them and leave one genuine comment each). From 2 Dec, send their DMs by hand, 5 a day at most. The drafts are in the session chat, **not in git** (prospect data).
- [ ] Claude: around 5 Dec, pull Metricool numbers and see which Reel did best.
- [ ] Claude: DM batch 2 (plumbing or electrical, Seattle), unless Mark wants more HVAC first.
- [ ] Claude: schedule Reels after 14 Dec, and draft the next LinkedIn post (Mark approves each one).
- [ ] Mark: delete the 63 stale branches locally; archive the Instagram posts with unsupported claims.
