---
name: 2026-11-29-acquisition-experiments-plan
description: CLAUDE.md gap review (proposed, not applied) and a ranked, compliance-checked plan for six acquisition experiments
type: session
created: 2026-11-29
status: active
---

# Acquisition experiments plan + instruction-file review (29 Nov 2026)

> **Update, 29 Nov (later):** Mark approved ("do all of it, I approve").
> - **Done:** the CLAUDE.md and `.clinerules` edits; the ICP decision ([[0024-icp-widens-to-residential-trades]]); F + D drafts in [[presale-offer-2026-11-29]]; the A CSV template at `scripts/templates/meta_ad_library_leads.csv`.
> - **Defaults used where Mark gave no answer:** budget stays $0; no deposits; Apollo free tier; hourly value is a placeholder.
> - **Still needs Mark:** metros and trades, the offer wording, lead release, hand-counting in the Ad Library.

> **Experiment B, first pull (29 Nov, Seattle, last 90 days).** Source: City of Seattle "Trade Permits" open data (`c87v-5hwh`, Socrata API, `data.seattle.gov` now allowed in the env). Aggregates only; names stay out of git.
> - **HVAC is a strong signal.** 189 contractors pulled 3,050 residential furnace/refrigeration/mechanical permits.
>   - Volume bands: 88 pulled 1–4, 62 pulled 5–19, 23 pulled 20–49, 16 pulled 50+. The top 10 hold 41%.
>   - The **85 mid-size (5–49)** are the first prospect pool: big enough to afford, likely without in-house marketing (inferred).
>   - A CSV of them was handed to Mark outside the repo, for import as Research Hold after enrichment.
> - **Roofing is weak in permits.** Only 102 roof-related building permits from 35 contractors, consistent with many reroofs not needing a Seattle permit (inferred). Roofing prospects come from the Ad Library (A), not permits.
> - **Portland has no permit API.** Its only route is a manual export from Portland Maps Reports (trade permits since Oct 2021).

> **Enrichment, top 20 Seattle HVAC (29 Nov, Mark approved).**
> - Apollo's free lookup matched only 2 of 10, so it was abandoned. **0 Apollo credits used.**
> - Owner (primary principal) and business phone came instead from the WA L&I contractor licence register (`data.wa.gov` `m8qx-ubtq`, public, the source Nova's `owner_finder` already uses).
> - Result: 16/20 have phone + owner; 10 high-confidence matches, 6 medium (check name/city), 4 none (look up by hand). 3 licences are not ACTIVE (confirm still trading).
> - Two loose fuzzy matches were wrong businesses and were cleared.
> - The list lives outside the repo (PII). Nothing has been called. **Before any call:** check Nova's suppression list, and remember the National DNC scrub is unconfigured (fail-open), so treat any number that may be a cell with care.

**Status: proposal only.** No instruction file was changed, nothing was sent, and no money was spent. The reference repos were cloned read-only into a scratch folder (not into Nova): `coreyhaines31/marketingskills` (MIT) and `Panniantong/Agent-Reach` (MIT). The "Whale" pack was not used because its source is unconfirmed.

## 0. Two conflicts to settle first

1. **ICP.** The new brief names plumbing, electrical, roofing, HVAC and GC. The current ICP ([[0015-med-spas-are-not-and-never-were-the-icp]], [[active-context]]) is West Coast custom home builders and high-end remodelers. Mark can overrule, but it needs a new ADR so Nova's planner and scorer (`score_lead_icp`) follow one owner.
2. **The approved first-conversation path.** [[0018-the-prospect-initiates-the-demo-call]] keeps the Retell demo number out of all copy and rules out automated cold calls. The user-level `orova-dm-outreach-voice` skill and the disabled "DM reply agent" put the demo number in cold DMs and auto-send replies. "Phone-first" is compatible only if it means **Mark dialling by hand** after DNC/consent gates; Retell stays inbound.

## 1. Instruction-file gaps (Task 1). Proposed edits, NOT applied

| Check | CLAUDE.md today | Gap | Proposed edit |
|---|---|---|---|
| Clear goal | "north-star = booked meetings" | ICP and current mode live only in the brief / active-context | 3-line "Goal & mode" block that **points to** active-context (no duplicated facts, per single-source rule) |
| File map | `app/`, `knowledge/`, `mission-control/`, skills | No `scripts/`, `tests/`, `social/`, vault folder map, where config/secrets live | Short table: dir → purpose → owner |
| Before big tasks | Session-start list + council | Council needs a plugin + local-only stop-gate, absent in cloud; no "plan first" rule | Mark council as optional when absent; add "multi-file / architecture / external-tool work: write a plan and get approval first" |
| Needs approval | Split across Hard boundaries, Engineering rules, brief §3 | Scattered; missing new categories | One "Needs Mark's explicit approval" list: sends/calls/posts, spend (incl. paid credits), deploys, credential/permission changes, lead release/deletion, **ICP changes, re-enabling scheduled tasks, adding external tools/skill packs, collecting deposits, publishing artifacts publicly** |
| Never do | "Do NOT" (vault hygiene only) | No platform-terms rules | Add: no automated Meta Ad Library / LinkedIn / Google Maps scraping; no logged-in browser automation on Meta, LinkedIn or X (Agent Reach "experimental" channels); no unverified skill packs; never re-enable the old IG DM agents; demo number never in copy |
| Next-model readiness | Test count hard-coded | Facts that go stale | Replace counts with "run the suite; last count in active-context"; keep instructions model-agnostic |

**`.clinerules` (56 lines) is the bigger risk:**
- **"Email Safety" contradicts the current policy.** It describes a 50 emails/day send cap, which reads as permission to cold-email; [[0021-agentmail-is-inbound-reply-only]] says cold email is not allowed.
- **References that point at things that no longer exist.** `HINDSIGHT_API_LLM_MAX_CONCURRENT` is not used anywhere in `app/`. The OpenClaw Node.js split-brain survives only in two skill files.
- **The "FABLE 5-aligned" tone rules are aimed at Nova, but they also bind Claude Code.** They say "max 25 words", "no bullets" and "cold intelligence", which clashes with CLAUDE.md's reporting rules.

Proposal: retitle `.clinerules` "Nova runtime persona", delete the stale sections, and make Email Safety point to ADR-0021.

## 2. Ranked experiments (Task 2)

Metric for all six: **cost per booked call** = (cash + Mark-hours × an hourly value Mark sets) ÷ booked calls. Baseline: 0 booked calls to date, so the first booked call sets it. Audience sizes are **not yet measured**: each experiment's first step counts them, and no numbers are invented here.

| Rank | Exp | Hypothesis | Audience size | Est. cost | Success metric | Kill threshold |
|---|---|---|---|---|---|---|
| 1 | **D Presale** | Contractors already losing leads will sign an interest form before anything new is built | 20 asks (from held leads + A) | $0 cash; ~6 Mark-hrs | ≥4 signed interest forms or ≥1 deposit from 20 asks | <2 forms after 20 completed asks → rework offer |
| 2 | **A Speed-to-lead to active advertisers** | Businesses paying for Meta ads feel slow follow-up most | Counted in day 2: active advertisers per trade × metro, **collected by hand** | $0 cash; Apollo free credits; ~4 hrs collection | ≥1 booked call per 15 reached | 0 booked calls after 30 reached |
| 3 | **B Signal scoring** | Fresh permits + active ads predict higher reply rate than registry lists | Permits from city open-data portals for 1–2 metros | $0 (public open-data APIs); dev time | Signal-scored cohort reply rate ≥2× registry cohort | No lift after 2 matched cohorts of 20 |
| 4 | **F Prompt test** | A "goal behind the task" prompt makes better research briefs | 1 real task (held-lead brief) | $0 | Mark picks the more useful output | n/a (one-shot) |
| 5 | **C Competitor log** | Public competitor plays show which offers/hooks earn engagement | 5 named agencies | $0; ~2 hrs/week | Log informs ≥1 tested hook within 2 weeks | Nothing actionable after 3 weekly entries |
| 6 | **E Short-form content** | Honest educational posts build profile trust that lifts DM replies | @orova.co followers (not booked calls) | $0; Meta must be reconnected | Profile visits/DMs from target trades | No inbound DM from ICP after 8 posts |

**Method flags (stop rules):**
- **Meta Ad Library (A).** Commercial (non-political) US ads aren't in the official API, and Meta's terms bar automated collection without permission. So browse it manually only: no scraper, no headless browser.
- **Agent Reach.** Its Instagram/Facebook/X/LinkedIn channels reuse your Chrome login to automate those sites. That conflicts with their terms, so don't use them. The public, non-login channels (web, YouTube, GitHub) are fine, after checking each site's terms. Ignore its sponsored LinkedIn and Google Maps scrapers (Bright Data, BrowserAct).
- **Reviews and job posts (B).** Don't scrape Google Maps or Indeed. For reviews use the Google Places API (paid, so it needs approval) or Yelp Fusion (free tier; only short-term caching allowed). Use job-post signals only through an API whose terms allow it.
- **Deposits (D).** These need refund terms and a payment tool, and none is connected. Interest forms (Tally, already in Make) need neither.
- **Content (E).** Use Meta's "AI info" label on photorealistic AI-generated media.
- **Every outbound message** needs sender identity (OROVA + Mark), a clear opt-out ("reply STOP / tell me not to contact you"), and suppression honoured immediately. Calls also need: DNC scrub (Nova's gate), local calling hours, and no artificial voice to cell numbers without consent. This is not legal advice; state mini-TCPA rules (FL, OK, WA, etc.) vary.

**Data location:** A/B leads enter via `POST /api/leads/import-csv` (defaults to Research Hold), so they land in the canonical store and show up in "OROVA CRM", with no second lead sheet. The CSV columns add `ad_url`, `trade`, `metro`, `ad_start_date` as evidence fields.

## 3. First 7 days (⚠ = needs Mark's approval)

| Day | Step | Who |
|---|---|---|
| 1 | ⚠ Decide ICP (sec. 0) and approve/reject CLAUDE.md + `.clinerules` edits | Mark |
| 1 | Run F: one held-lead research brief, standard vs goal-seeking prompt; Mark picks | Claude |
| 1 | ⚠ Pick 2 metros × 2 trades and the budget cap | Mark |
| 2 | Build the A CSV template + import mapping; count active advertisers by hand in the Ad Library for the 4 cells | Claude (template), Mark/VA (manual browsing) |
| 2 | B: pull 90 days of permit filings from the chosen cities' open-data portals; prototype as extra evidence in the existing scorer (extension-first) | Claude |
| 3 | ⚠ Enrich top 20 via Apollo (free credits; each lookup is consumed) | Mark approves, Claude runs |
| 3 | D: one-page offer + 60-sec demo script with placeholders, opt-out and sender ID; Tally interest form draft | Claude drafts |
| 4 | ⚠ Approve offer, demo, form wording | Mark |
| 4 | C: dated profiles of 5 competitor agencies from public sites/reviews (marketingskills competitor-profiling method) | Claude |
| 5 | ⚠ Release ≤20 leads, lead by lead, for presale asks (manual calls/DMs by Mark) | Mark |
| 6 | ⚠ After IG archive + Meta reconnect: approve 2 of the 4 caption drafts for the queue | Mark |
| 7 | Tally results, compute cost per booked call per experiment, apply kill thresholds, write next-week plan | Claude |

## 4. Open questions for Mark

1. **ICP:** move to plumbing/electrical/roofing/HVAC/GC, keep builders/remodelers, or test both side by side?
2. **Metros and trades:** which 2 × 2 to start with? (Held leads are WA/OR/CA-heavy.)
3. **Budget cap:** $0 still, or a cap for Places API / paid enrichment?
4. **Deposits:** allowed? If yes, amount, refund terms, payment tool.
5. **Hourly value of your time** for the cost-per-booked-call maths.
6. **Approved enrichment provider:** Apollo free tier, or another?
7. **"Phone-first":** confirm it means you dialling by hand, with Retell staying inbound-only.
