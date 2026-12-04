---
name: orova-reels
description: OROVA's Reel pipeline: research, 10 hooks scored down to 1-3, a 9-part script with two aha moments, humanizer pass, five-still QA before the final render, lead-magnet CTA, then Metricool. Use whenever making, rewriting or scheduling an OROVA Reel or short video.
---

# OROVA Reels: the pipeline (owner process, 30 Nov 2026)

Run every Reel through these steps in order. Nothing is scheduled until Mark says yes.

## 0. Strategy
- Plan topics and the posting mix with `/content-strategy-sms` and `/content-calendar-sms`. Once posts have data, use `/performance-analyzer-sms` and `/content-pattern-analyzer-sms` (feed them Metricool numbers).

## 1. Research (what's working)
- Read `reference-reels.md` in this folder: Reels we've studied, the format and hook lessons we kept, and what not to copy.
- Read the swipe file if one exists (`/ig-viral`). Reading only: no scraping, no logged-in automation of Meta (CLAUDE.md "Never").
- What contractor-marketing sources agree on (vendor sources, directional):
  - a tense, specific first line in the first 3 seconds;
  - local and seasonal angles (city, permits, weather);
  - real, process-style content over polished brand content;
  - "first to answer wins".
- **Never use vendor statistics** (e.g. "missed calls cost $126k") as fact.

## 2. Hooks: write 10, keep 1-3
- Write 10 spoken hooks with different formulas (`.claude/skills/ig-reel/hooks.json`). Score them:
  `python3 .claude/skills/ig-reel/hookscore.py hooks.txt`.
- Keep a hook only if it scores **75+** and every claim in it is true. Drop any hook that needs an unverified fact ("most shops answer late").
- The on-screen hook card is up at frame 1, says the claim in 6 words or fewer, and sits in the safe zone.

## 3. Script structure (9 parts, owner framework)

| # | Part | Job |
|---|---|---|
| 1 | **Hook** | Stop the scroll. 8 words or fewer, spoken by about 2.5s. |
| 2 | **Lock-in zone** | Why this matters to the viewer, in one line. |
| 3 | **Body block 1** | Ends on **aha #1**: a reframe they hadn't seen ("the job often goes to whoever answers first"). |
| 4 | **Rehook** | A pattern break that re-earns attention ("Here's what most shops get wrong."). |
| 5 | **Body block 2** | Ends on **aha #2**: the deeper, practical insight ("a fast reply gets decided before the lead lands"). |
| 6 | **Rehook 2** | A short push into the action ("So decide it tonight."). |
| 7 | Body block 3 (optional) | The how: concrete, copyable. |
| 8 | Closing (optional) | Echo a word from the hook so the replay loops. |
| 9 | **CTA + aligned lead magnet** | One ask, tied to a real asset that matches the topic. Current magnet: "Comment CHECKLIST" → Mark DMs the one-page checklist (`social/lead_magnet/OROVA_2-line_lead_reply_checklist.pdf`). |

**Double Aha:** the viewer should have two light-bulb moments, one at the end of block 1 and one at the end of block 2. If either aha is missing, rewrite before rendering.

## 4. Humanize
- Run the script and the caption through `/humanizer` (rewrite), then `/slopbeth` (second pass: keeps facts, cuts filler) and score with `python3 .claude/skills/ig-human/detect.py script.txt`.
- **No "isn't X, it's Y" contrasts.** They're the strongest AI tell.
- Add concrete true details: times, numbers, places, names.
- Vary sentence length.
- Target human score **60+**, with zero slop terms and zero fingerprint characters.
- Time it: `python3 .claude/skills/ig-reel/beats.py script.txt --target 35`. Aim for 30-40s and fix every flag.

## 5. Build and QA before the final render (Beatreel)
- Script JSON next to the Reel: `social/reel_NN_slug/reel_NN.json`, with `"caption_y": 260` so captions clear Instagram's top bar (safe zone y 230-1440 on 1080x1920; keep the right 230px clear).
- `beatreel board` → pull **five stills** spread across the Reel (about 6%, 25%, 50%, 72% and 95%) → **look at every one** and check:
  - text clipped or off-frame;
  - captions inside the safe zone;
  - hook claim visible at frame 1;
  - stray characters (curly quotes in captions: remove quote marks from spoken lines);
  - icons render;
  - facts match the source;
  - no price, results, demo number or invented stats.
- Fix, re-board, re-check. Only then run `beatreel make`, and spot-check two frames of the final mp4.

## 5b. Retention upgrades (from `short-form-video` + `caption-animation`, 30 Nov)
- **A visual change every 2-4s, with uneven gaps.** No beat holds one static card longer than about 3s. Split long lines into 2 shots (`shots` with `at: "word:..."`). Beatreel prints `! held Xs` warnings; fix every one over 3s.
- **Captions in short pages:** `"caption_words": 4` (2-4 words per page). Keep the 64px bold size, high contrast, inside the safe zone.
- **Loop the ending:** the last frame should echo the first (same sticker or stamp as the hook), and the last line should repeat a hook word.
- **Open loop in the first 3s and close it last.** Don't answer the hook early.
- **Biggest upgrade still open:** Mark on camera (face + voice) instead of the AI voice over cards. The `video-agent-skills` repo (Melvynx, MIT) can edit his phone takes locally, if Mark films.

## 6. Publish
- Mark approves, then schedule via **Metricool** (IG + FB Reel, `isAiGenerated: true`), 23:00 UTC+8 = 07:00 Seattle.
- The media URL is the committed mp4 on GitHub raw. Metricool copies it on upload.
- The caption follows the same rules: humanized, sources named, 3-5 hashtags, CTA = the same keyword.
- When someone comments the keyword, Mark DMs them the checklist by hand.
