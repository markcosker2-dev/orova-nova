---
name: 2026-12-17-numbers-vox-photos
description: NUMBERS paper-look test v2 adds four public-domain/CC0 halftone photos (test only, nothing scheduled changed)
type: session
created: 2026-12-17
status: active
---

# NUMBERS paper-look test, v2 with photos (17 Dec)

**Ask (Mark, 17 Dec):** the paper-explainer ("Vox style") NUMBERS test looked good, but add photos in that style.

**Done (local/tested, files in project files only):**
- `reels-vox-test/NUMBERS_vox_v2.mp4`, 19.97s. Same script, Kokoro voice, timing and "Comment NUMBERS" ending as v1.
- Four photos added as black-and-white halftone prints or white-edged cut-outs: a framer on a roof truss (hook), a hand holding a phone (lead in), a worker with a shovel ("2 jobs"), and a house frame with trusses ("2 jobs × $20,000").
- All four are public domain (US government: NIOSH, FWS) or CC0, from Wikimedia Commons. Nothing from Vox was used. The source, licence and author of each are in `reels-vox-test/NUMBERS_vox_v2_photo_credits.md`.
- Updated page, processed PNGs and the halftone/cut-out script: `reels-vox-test/source/v2/`.

**Not changed:** Metricool. The scheduled NUMBERS (v2, flat look) still posts 19 Dec at 23:00 SGT. No other reels were touched. The flat-colour look stays the default until Mark decides.

**How the photos were fetched (cloud):** `upload.wikimedia.org`, Pexels and Unsplash are blocked. `commons.wikimedia.org/w/thumb.php?f=<File>&w=1400` serves resized copies, and `index.php?title=File:<name>&action=raw` gives the licence wikitext. The Commons API answered 429 (rate limit), so files were found by web search instead. Cut-outs use `rembg` (u2net).

## v3: full collage edit (17 Dec, later)

**Ask (Mark):** "create a full vox edit". He sent four example images, for style only.
- `reels-vox-test/NUMBERS_vox_v3.mp4`, 19.97s. Same script, voice and ending as v1 and v2.
- Photos now lead every beat. The look uses torn-edge prints (one colour strip in the hook), halftone cut-outs with an orange offset outline, yellow hand-drawn circles, a glowing yellow route from the phone to the house, tape, yellow and white tags, and grid-paper, newsprint and dark sheets on a dark desk. There is no green, no Vox logo and none of Mark's example images.
- Adds an 1893 public-domain house drawing with floor plans. Credits: `reels-vox-test/NUMBERS_vox_v3_photo_credits.md`. Source: `reels-vox-test/source/v3/`.
- Metricool is still unchanged.

## v4: scroll-stop + follow version (17 Dec, 10 PM SGT)

Mark asked whether v3 was scroll-stopping and worth a follow. Our honest answer was "not yet": the first frame was static, the hook stated a fact instead of opening a gap, and there was no reason to follow. He then asked for the fix.
- `reels-vox-test/NUMBERS_vox_v4.mp4`, 24.9s. Contrarian hook ("Stop judging Facebook ads by cost per lead", with the last part struck through), motion from frame 1, a "BUILDER AD MATH #1" series tag, and a "Follow for one number a week" line before the NUMBERS keyword.
- Notes and a draft caption are in `reels-vox-test/NUMBERS_vox_v4_notes.md`. Plan: run it as a Trial Reel against the scheduled NUMBERS, judged on 3-second view rate, sends and follows.
- Research basis: Instagram creator guidance (hook in the first 3s, track View Rate) and Mosseri's signals (watch time, likes per reach, sends per reach), plus `reel-research/OROVA-reel-quality-playbook.md`. Metricool unchanged.

## v4 goes live in the Dec 19 slot (17 Dec, 10:30 PM SGT)

Mark picked "Swap it into the Dec 19 slot" on a decision card.
- The Metricool post (brand orova.co, IG + FB Reel, 19 Dec 23:00 SGT, same post uuid) now carries NUMBERS v4 and a new caption. Line 1 is the series hook, line 2 is the NUMBERS keyword, and it adds "Follow for one number a week."
- Media source: `social/reel_37_numbers/reel_37_numbers_vox_v4.mp4` on branch `claude/project-thread-tba0zj` (Metricool copied it to its own storage).
- After 48h, compare 3-second view rate, sends and follows with the earlier flat-look reels.

## Template test v5 (17 Dec, late)
- Mark sent two style references (dark newsprint title card with huge serif + torn photo strip; torn-print collage on a purple-blue gradient with map route and highlighter bars) and asked for a test reel showing what all future reels would look like. Style only: none of his images, no Vox logo.
- Built TEST_template_v5.mp4 (27.6s, remodelers, "A lead isn't a job yet": four stops from Facebook lead to site visit, keyword ROAD). PD/CC0 photos only (1906 carpenters, Sanborn map, FSA prefab house, sky). Files in project files reels-template-test/. Not posted; Metricool untouched. The ROAD "map" lead magnet doesn't exist yet.

## Grid template applied to the other reels (17 Dec, late)
- Mark OK'd the grid version ("perfect") and asked to change the other reels. Re-made FORM, PLAN, ADS, QUESTIONS and HEADLINE in the grid template with their original voice lines (captions unchanged). MP4s in social/reel_*/reel_*_grid.mp4 for Metricool to copy. Not swapped yet; each swap waits for Mark's yes. NUMBERS v4 (Dec 19) left as is.

## 18 Dec (SGT): v5 reels, follow-worthy fixes
- Research doc on scroll-stopping, follow-worthy reels (Claude Doc). Key signals: watch time, likes and sends per reach; first 3s; series earns follows.
- FORM iterated v3 -> v5. Mark picked the deeper Kokoro voice am_fenrir (speed 1.2, tight gaps) and a driving beat. v5 adds series pill OROVA AD FIX #2-#6, zoom punch + shake in the first 3s, a full-screen follow card ("Follow for one ad fix a week"), and a loop tear back to the title.
- All 5 (FORM, PLAN, ADS, QUESTIONS, HEADLINE) re-rendered as social/reel_*/reel_*_v5.mp4; captions in social/reel_36_form/captions_v5_all.md (send + follow lines). Not swapped into Metricool yet: needs Mark's yes.
