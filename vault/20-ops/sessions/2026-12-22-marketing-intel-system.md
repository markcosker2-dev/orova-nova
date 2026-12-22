---
name: session-2026-12-22-marketing-intel-system
description: Started the marketing-intelligence system - audit, source access check, transcript pipeline, architecture and specs
type: session
created: 2026-12-22
status: active
---

# Session: marketing-intelligence system, stage 1 (2026-12-22)

## What changed
- New `vault/90-docs/marketing-intel/`: audit, source inventory + register,
  architecture, Meta API and safeguards specs, Claude Code research, roadmap.
- New `scripts/marketing_intel.py` (ingest/chunk/resume/validate) and
  `tests/test_marketing_intel.py` (10 pass). `.gitignore` excludes
  `data/mi-transcripts/`. ADR-0030 (proposed).
- Nothing deployed, nothing sent, no spend. Docs + a standalone script only.

## Why
Mark's 19 Dec brief ("go" on 21 Dec). First step per the brief: audit and a
proven ingestion pipeline before scaling.

## Findings
- All 31 sources are unreachable from the cloud: `www.youtube.com`,
  `instagram.com`, `developers.facebook.com` are blocked; vidIQ transcripts
  cost 5 credits and the balance is 4. Nothing has been watched.
- The brief lists 31 sources, not five.

## Follow-ups
- [x] www.youtube.com allowed on the cloud env; YouTube then blocks with its anti-bot page, so the cloud route is closed.
- [ ] Mark: link his computer (card in thread).
- [ ] Mark: send A01 (Instagram reel) text or a recording.
- [ ] Pilot one section, then scale (ROADMAP steps 3-6).
- [x] PROGRESS / active-context lines added after PR 299 merged.

## Later on 22 Dec: transcripts, knowledge base, skills

- All 30 YouTube transcripts pulled through Mark's computer (42 hours); only the Instagram reel is missing.
- Extracted the 17 core ad videos into `90-docs/marketing-intel/sources/`, cross-referenced into `kb/`.
- Added 5 `orova-*` marketing skills with eval cases, and `scripts/ad_economics.py` (break-even numbers).
- Open for Mark: playbook rule K2 is disputed by one source (P-META-06).
- Then extracted V17, V20, V23, V24 (not yet in `kb/`). Paused for the two-thread limit.
- Not done: A02, A03, A04, A07; gap search of the 5 long courses; model runs of the eval cases.
- Resumed the same day: extracted A02, A03, A04, A07; searched V13, V14, V15, A05, A06 for gaps only; added the new findings to `kb/`. 30 of 31 sources covered. Still open: eval model runs, A01, trade seasons and sales cycles, reading Meta's ads MCP docs.
