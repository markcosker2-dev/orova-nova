---
name: 2026-12-17-january-lead-gen-reels
description: ADS, QUESTIONS and HEADLINE reels for January, saved as Metricool drafts (not scheduled live)
type: session
created: 2026-12-17
status: active
---

# 17 Dec: three January lead-gen reels (drafts)

**Ask (Mark, via his Duet channel):** 3 new faceless reels with the orova-motion-reels skill, saved to Metricool as drafts only (IG + FB Reel), no change to existing posts.

**Lessons applied (Metricool, 7 live IG reels, 2-14 Dec):** the hook that held best named Facebook leads and told the viewer what to do; scene-setting hooks lost people; 0 comments on all 7. So: audience + instruction hook, keyword in caption line 2, a new keyword per reel, the comment acted out at the end, under 20s.

| Reel | Audience | Keyword | Length | Draft date (SGT) |
| --- | --- | --- | --- | --- |
| reel_39_ads | Remodelers | ADS | 15.3s | 2 Jan 2027, 23:00 |
| reel_40_questions | Home + pool builders | QUESTIONS | 15.1s | 6 Jan 2027, 23:00 |
| reel_41_headline | HVAC | HEADLINE | 14.9s | 9 Jan 2027, 23:00 |

- Files: `social/reel_39_ads/`, `social/reel_40_questions/`, `social/reel_41_headline/` (script, caption, mp4). Project files `reels-jan/` also holds `dm-replies.md` (the 3 openers, 3 questions, 5 first lines Mark sends by DM; drafts for him to edit).
- Engine (`social/_engine/motion.html`) gained scenes: `admock` (labelled example Facebook ad: logo/kitchen image, strike-through headline, swipe-away), `pin`, `acct`, `notify`; logo inverts on dark backgrounds; arc text no longer overlaps itself. `build.py` reads `speed` from the script (1.05 here).
- No stats, results or clients. Ads, phone and towns on screen are labelled mockups/examples.
- Metricool media is served from this branch's raw GitHub URL at a fixed commit; Metricool copied it to its own storage.
- Open: Mark reviews each draft and says yes before anything goes live. If PR 287 merges first, `motion.html`/`build.py` conflict: keep this branch's version (a superset).
