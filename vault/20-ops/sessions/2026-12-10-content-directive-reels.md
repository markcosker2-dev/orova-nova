---
name: 2026-12-10-content-directive-reels
description: Missed-call maths reels (28-35), lead magnet update, and the Metricool/Buffer schedule to Dec 30
type: session
created: 2026-12-10
status: done
---

# 10 Dec 2026: content directive reels and lead magnets

## What was done
- Mark's 10 Dec content directive was tested on one scenario (missed roof call), then rolled out as voiced, physics-driven Canvas reels. Each reel is one HTML page (fixed-step physics, logo palette with silver/gold accent, no green, strict text zone) plus a Kokoro voiceover. Scene lengths follow the voice.
- Reels in this PR (`social/reel_28` to `reel_35`): missed roof call, HVAC heatwave, kitchen request, cold quotes, review ask, setup flow, 50-week formula, 9 PM quote request.
- Lead magnets updated (LEAK calculator + worksheet, CHECKLIST, TEXTS): missed calls a week x close rate x average job x weeks; revenue, not profit; OROVA-only footer; no green.

## Schedule (all approved by Mark one reel at a time)
- IG + FB via Metricool, 23:00 SGT: Dec 10 roof, Dec 11 HVAC, Dec 14 kitchen, Dec 16 cold quotes, Dec 18 review ask, Dec 21 setup, Dec 23 formula, Dec 26 9 PM quote request.
- LinkedIn via Buffer, 22:00 SGT: Dec 11, 14, 16, 18, 21, 23, 28, 30 (same reels, LinkedIn text).
- Metricool and Buffer copied the media from raw GitHub URLs pinned to commits on this branch.

## Rules learned
- Never claim OROVA answers phones, texts back or auto-sends (ADR-0026). The setup reel says "what I'm building OROVA to do".
- Every number is sourced or labelled as an assumption; totals are labelled revenue, not profit. Mark found "in play" unclear, so use "revenue at risk".
- CI: the secret scan reads the literal value of 2 to the power 32 as a phone number, so write it as `2 ** 32`; CodeQL wants `replace(/\*/g, '')`.

## Open
- Mark to make the LEAK calculator artifact public from its Share menu.
- Open IG/FB slots: Dec 28, Dec 30, Jan 2, Jan 4.
