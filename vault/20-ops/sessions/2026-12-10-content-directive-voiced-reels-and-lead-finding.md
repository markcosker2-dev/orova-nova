---
name: session-2026-12-10-content-directive-voiced-reels-and-lead-finding
description: 9-10 Dec. Faceless, voiced physics-reel engine, content directive and 4-part arc, schedule rebuilt (IG/FB to 21 Dec, LinkedIn via Buffer to 23 Dec), reference-reel lessons, lead-finding method and what failed
type: session
created: 2026-12-10
status: done
---

# Session: content directive, voiced reels and lead finding (9-10 Dec 2026)

Follows [[2026-12-04-deploys-cleanup-and-lead-magnets]]. Program state: [[PROGRESS]]. Nothing here was sent, deployed or spent. Prospect names live in the project's shared files, never in git.

## Brand and voice rules (Mark, 9-10 Dec)
- **No green** ("tacky"). Match the black OROVA logo: black `#0a0a0b`, white, charcoal `#1d1d21`, flat silver `#a7a9ad`, one gold accent `#b8975a` on a single number per post.
- **Say OROVA as a word**, "oh-RO-va", never spelled out. Kokoro spells all-caps words, so each script needs a pronunciation override.
- **Faceless.** Mark won't show his face and can't film. Use licensed stock, calculator crops and labelled mockups only. Don't put the internal dashboard screenshot in public posts.
- Every reel gets a voiceover. Scripts must literally match the visuals, and every number must add up.
- **Honesty:** OROVA does not answer phones or send missed-call texts (ADR-0026). Copy sells the maths and the free calculator, never "my AI intercepts calls". Use "what I'm building OROVA to do" for anything not live.

## Content directive and 4-part arc
Mark's 10 Dec master directive: missed-call revenue maths, clinical tone, no AI buzzwords, plain HTML/CSS/Canvas animation with real physics and strict text margins. Arc for every post: **Leak (0-3 s), hard maths, cost of delay, one low-friction CTA.** Every figure is revenue, not profit, and says so. Close rates and call counts are labelled assumptions.

5-post map (roof, HVAC peak season, kitchen remodel, cold quotes, 50-week formula) plus review-ask and setup reels. Sourced job values: roof $9K-$22K Seattle, central AC $3K-$15K, minor kitchen median $20K (Houzz 2026). Roof maths: $9,000 x 1 in 4 = $2,250 per call; 2 a week x 50 weeks = $225,000 revenue. Copy files: `directive-test/` in project files.

## The voiced physics reel engine
- Source: project files `directive-test/source/` (one HTML page per reel, plus `render.js`, `durs.py`, `mix.py`, `voice/tts.py` and per-reel voice JSON).
- Each page is canvas 2D with a `?seed=N` palette pick from the logo greys, text confined to a top zone, graphics clipped to a viewport, and violations logged.
- Voice: **Kokoro via `kokoro-onnx` (pip)**, model files from the kokoro-onnx GitHub releases (`model-files-v1.0`). Hugging Face is blocked from the cloud container; this route works. Scene lengths follow the voice through `?dur=` (a time warp in the HTML), computed by `durs.py`.
- Render: serve the folder over http (`file://` taints the canvas), run `node render.js`, then `python mix.py` for the physics-driven sound effects and voice lines.
- vidIQ has 4 credits (reset 4 Jan), so it can't do voiceovers.
- Renders die when a turn ends; keep the turn open until done.

## Schedule (as of 10 Dec)
- **Instagram/Facebook via Metricool, 23:00 SGT:** all six slots 10-21 Dec are now the new voiced style (roof 10th, HVAC 11th, kitchen 14th, cold quotes 16th, review ask 18th, setup 21st). Nothing scheduled after 21 Dec.
- **LinkedIn via Buffer** (free: 3 channels, 10 scheduled posts; Mark's personal profile, no company page): six posts 11-23 Dec at 22:00 SGT, same reels with text-first copy. Nothing after 23 Dec. Next batch from 21 Dec, about 3 a week.
- **Pending:** the 50-week formula reel (keyword LEAK) is rendered but has no slot yet. Show Mark each new reel before swapping or scheduling.
- Keywords: remodel CHECKLIST, cold quotes and review ask TEXTS, setup SETUP, roof/HVAC/formula LEAK.
- Earlier motion-design batches (reels 21-27) stay unscheduled; Mark's preferred direction became the physics style.

## Reference-reel lessons (10 Dec, three reels read in Mark's browser, muted)
Two faceless reels (32 s and 51 s) won with a stamped title block at 0 s, props with physics every 2-3 s, one copyable artefact (a real short message typed out on screen), numbers with a source, a loop back to frame 1 and a "comment WORD" CTA. The 99 s reel needed a face and relied on scraping a competitor's ad engagers for mass DMs: **not copied, banned by CLAUDE.md.** Full notes are in project files `reel-research/reference-reels-10dec.md`.

## Lead magnets (PR #265, open)
Three PDFs and the calculator refreshed to a weekly-calls model, OROVA-only footer, no green. The LEAK Claude page is republished as v3 and still private. **Calculator public link is not shared yet.**

## Lead finding: what worked and what failed (10 Dec)
- Mark approved signal-based finding (batch 2: 8 leads, CSV in project files, not git). Batch 1's five HVAC shops are in the 4 Dec doc; don't re-DM.
- **Worked:** Indeed search pages (small HVAC or plumbing shops hiring a dispatcher or CSR) scraped through Firecrawl. A shop hiring to answer phones is a real missed-call signal.
- **Wrong signals:** public award records (USAspending, NAICS 238160/238220) yield mostly federal and commercial firms, a poor fit for a homeowner-lead pitch. Roofing job posts are mostly estimators and sales. The paid `jobs_search` tool returned little.
- **Fit check:** OROVA sells Meta lead ads and Never-Miss-A-Job (ADR-0026). It does **not** answer phones, so pitch lead capture and follow-up, not call answering.
- DMs stay no-link; the calculator is offered only after a reply. Mark sends by hand, max 5 a day.
- Declined on purpose: scraping competitors' ad engagers, mass DMs.

## Open items
1. Merge #265 (Mark's explicit OK plus a fresh Drive `nova_backup_*.db` check first). #264 (reel scripts and renders) is also open.
2. Share the calculator public link.
3. TCPA lawyer review before client #1.
4. Schedule the formula reel; plan new slots after 21 Dec (IG/FB) and 23 Dec (LinkedIn).
5. Metricool and Buffer first numbers once posts have run.
