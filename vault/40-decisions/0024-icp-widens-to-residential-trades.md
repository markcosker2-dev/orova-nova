---
name: 0024-icp-widens-to-residential-trades
description: Owner decision 29 Nov 2026 — the target market widens from custom builders/remodelers to residential contractors in five trades, tested one narrow niche at a time
type: decision
created: 2026-11-29
status: active
supersedes: the ICP vertical list in 0015-med-spas-are-not-and-never-were-the-icp (its med-spa exclusion and "Nova may never switch verticals on its own" rule stand)
tags: [icp, adr, owner-mandate]
---

# ADR-0024 — The ICP widens to residential trades, tested one niche at a time

**Status:** Accepted · **Date:** 2026-11-29 · **Decided by:** Mark (owner brief of 29 Nov 2026, approved with "do all of it, I approve").

## Context

Until now the ICP was West Coast custom home builders and high-end remodelers, with luxury real-estate top producers second ([[0015-med-spas-are-not-and-never-were-the-icp]]). Mark's 29 Nov brief describes OROVA as serving **residential contractors: plumbing, electrical, roofing, HVAC and general contracting**. It asks for acquisition experiments across those trades ([[2026-11-29-acquisition-experiments-plan]]).

The existing strategy argues the opposite pull: OROVA's only real moat is proof in one narrow niche (`business_context.json`, "our_only_moat"). Widening without a rule would spread a pre-revenue, $0 operation across five markets with no proof in any.

## Decision

1. The target market is **residential contractors in five trades**: plumbing, electrical, roofing, HVAC, and general contracting. General contracting includes custom builders and remodelers, so the old ICP sits inside it.
2. **Experiments run one narrow cell at a time.** A cell is one trade in one metro. A trade earns more effort only when it produces booked calls at an acceptable cost per booked call.
3. The West Coast stays first. Med spas stay excluded. Nova still may never switch or add verticals on its own.
4. Until the follow-up below ships, the live scorer and `business_context.json` still describe the old ICP. Don't treat a low builder-centric score as a reason to drop a trades lead from a Mark-chosen experiment cell.

## Consequences

- **Easier:** more addressable prospects, and the speed-to-lead offer fits trades that already run ads.
- **Harder:** the copy, call script and scorer were written for builders. Each trade needs its own pain diagnosis; a roofer's storm-season lead spike is not a builder's six-month sales cycle.
- **Follow-up (needs its own reviewed PR):** update the canonical facts in `knowledge/` and recompile; update `business_context.json`'s ICP and vertical lists; extend `score_lead_icp` with per-trade fit. Tests and the full gate must pass before merge.
- **Given up:** the single-niche focus. It's now earned per cell, not assumed.
