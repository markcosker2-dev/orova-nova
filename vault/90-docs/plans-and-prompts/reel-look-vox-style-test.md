---
name: reel-look-vox-style-test
description: Reel look - Vox style (TEST). Paper-explainer look, trial on NUMBERS only; flat colour stays default
type: doc
created: 2026-12-17
status: active
---

# Reel look - Vox style (TEST)

**Status: test only (17 Dec 2026).** The flat-colour look in the `orova-motion-reels` skill stays the default. This look was tried on one reel (NUMBERS) as a separate file. Nothing in Metricool changed. Use it for more reels only if Mark says so.

It is an original paper-explainer style. No Vox logo, footage or copied graphics. Faceless.

## Keep from the default
- Hook as big type in frame 1: trade + Facebook ads + a consequence or money number, max 10 words.
- A visual change every 1.5-2.5s. Under 20s.
- Real assets only. No invented results. Example numbers are labelled "example".

## The look
- Textured paper background: off-white newsprint `#efe9dd` with grain and a faint fold. Dark beats on charcoal paper `#1d1c1a`.
- Each beat sits on a cut-out document or screenshot card, tilted 1-3 degrees, soft shadow: invoice line, spreadsheet row, real calculator crop, phone notification, sticky note.
- Yellow highlighter sweep `#ffc83d` across the key word or number as it is spoken.
- Orange `#ff5a36` only for hand-drawn circles, arrows and underlines.
- Numbers count up, then grow into a simple labelled bar. One chart idea per beat.
- Slow push-ins and pans across one paper desk, ease-in-out.
- Serif for hook and takeaway, clean sans for labels, 2-4 words per line.
- Paper and pen sounds on moves; calm piano or low synth bed under the voice.
- Drop: flat colour swaps, the HUD (crop marks, timecode, scene counter), slam-in type.
- Last beat: sticky note "Comment KEYWORD" circled in orange.

## How the NUMBERS test was built
- Same script, same Kokoro voice settings as the scheduled NUMBERS v2 (am_michael, speed 1.1, gap 0.2s), same length (19.97s), same keyword ending.
- Engine: `vox.html` (Canvas 2D, one world "desk" with stations 1400px apart, camera pans 0.55s ease-in-out, 1.00 to 1.05 push-in per beat). Fonts: Source Serif 4, Inter, Caveat (OFL, from @fontsource). Sound: `mix_vox.py` (synth paper slide, pen, marker, piano bed at -30 dB).
- Files (project files, not git): `reels-vox-test/` holds NUMBERS_vox.mp4, the current NUMBERS for comparison, stills and the source.
- No real NUMBERS calculator crop was available in the cloud, so beat 9 uses a blank "Your numbers" worksheet card instead.
