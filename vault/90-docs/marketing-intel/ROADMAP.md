---
name: marketing-intel-roadmap
description: Prioritised roadmap, dependencies, risks and costs for OROVA's marketing-intelligence system (22 Dec 2026)
type: doc
created: 2026-12-22
status: active
---

# Roadmap, dependencies, risks and costs (Stage 8)

Ordered by what unblocks client #1 soonest. Complexity: S (hours), M (a day
or two of sessions), L (a week+). Cost is money; all $0 unless stated.

| # | Step | Depends on | Size | Cost | Status |
|---|---|---|---|---|---|
| 1 | Pipeline + register + validation gate | none | S | $0 | **done** (this PR) |
| 2 | Unblock transcripts: cloud allowlist tried 22 Dec, YouTube's anti-bot page blocks it; link Mark's computer and use its browser | Mark | S | $0 | **waiting on Mark** |
| 3 | Pilot: fetch one source, extract one section, validate, review the note with Mark | 2 | S | $0 | next |
| 4 | Fetch + chunk all 30 YouTube sources; record durations and coverage | 3 | S | $0 | |
| 5 | Extract the 24 marketing videos, section by section (≈ 6-10 sessions at ~10 sections each, depending on real durations) | 4 | L | $0, Pro usage | |
| 6 | Cross-reference into `kb/` with CONSENSUS / CONTEXT-DEPENDENT / CONFLICTING, playbook as a source | 5 | M | $0 | |
| 7 | Process A01-A07; update [[CLAUDE-DEV-RESEARCH]] | 2, A01 text from Mark | M | $0 | |
| 8 | Write `orova-ad-copy` + `orova-meta-strategist` with evals (highest value for client #1) | 6 | M | $0 | |
| 9 | Write `orova-creative-brief`, `orova-client-research`, `orova-campaign-analyst` with evals | 6 | M | $0 | |
| 10 | Meta app + Business Verification + system user (read-only first) | Mark's approval (new external tool, credentials) | M | $0 (Meta charges nothing for API access) | not started |
| 11 | Budget/approval guards in `app/client_engine/` (TDD, writes disabled by default) | 10, Mark's approval of the plan | L | $0 | not started |
| 12 | Read-only insights + weekly analyst report from the API | 10 | M | $0 | |
| 13 | Draft-campaign creation (PAUSED) behind approval records | 11, App Review / Full access | L | $0 | |

## Inputs and permissions needed from Mark

1. **Link his computer** (step 2). The cloud route failed on YouTube's
   anti-bot page, so the browser on his machine is the free route left.
2. **Instagram reel A01:** paste its caption/voiceover text, or upload a
   screen recording.
3. **Check the list:** the brief says five videos; it lists 31. Confirm all 31
   are wanted, or mark which matter most so they go first.
4. Later, before step 10: OK to create a Meta developer app under OROVA's
   Business portfolio (needs his Facebook login and business documents for
   verification).

## Risks

| Risk | Effect | Mitigation |
|---|---|---|
| YouTube blocks caption requests from cloud IPs even with the host allowed | step 4 partly fails | errors recorded per video; device browser route for the rest |
| Some videos have no captions | can't extract with timestamps | flagged in register; Mark decides on audio transcription (Whisper locally is free but needs the video file, which means downloading: needs his OK) |
| Pro usage runs out mid-extraction | lost work | one section per unit, `next`/`done` resume |
| Experts give generic or SaaS/e-com advice | wrong lessons for contractors | home-services fit column on every principle; playbook as counterweight |
| Copyright | public repo exposure | transcripts never committed; short quotes only |
| Meta access takes weeks (App Review, verification) | API features late | read-only and manual Ads Manager runs first; client #1 doesn't need the API |
| AI overreach on budgets | real money lost | deterministic guards, PAUSED creation, writes off by default, outbound gate hook |

## Costs

- Now through step 9: **$0**, Pro usage only.
- Meta API: no fee. Ad spend is the client's, paid to Meta directly.
- Optional later (each needs Mark's yes): vidIQ credits for transcripts
  (5/video), AI image/video credits for creative, a paid Render plan if the
  free tier can't hold the integration's state.
