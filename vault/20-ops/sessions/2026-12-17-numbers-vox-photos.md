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
