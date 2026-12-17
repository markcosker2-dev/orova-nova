---
name: orova-experiments
description: Run, log and judge OROVA's acquisition experiments (presale, Ad Library speed-to-lead, permit/market signals, competitor log, content, prompt tests) by cost per booked call, with the compliance and platform-terms preflight every step must pass. Use when working on prospect lists, experiment cells, presale asks, competitor research, or reporting experiment results.
---

# OROVA acquisition experiments

The plan and ranking live in `vault/20-ops/sessions/2026-11-29-acquisition-experiments-plan.md`; the ICP in ADR-0024; current cells in `vault/10-brain/active-context.md`. Read those first. This skill is the **how**.

## Cells

A cell is **one trade × one metro** (e.g. roofing × Seattle). Every lead, ask and result is tagged with its cell. A cell earns more effort only by producing booked calls at an acceptable cost. First cells (29 Nov): Seattle and Portland × roofing and HVAC.

## The one metric

`cost per booked call = (cash spent + Mark-hours × hourly value) / booked calls`, per cell and per experiment.

- A booked call is a confirmed meeting on Mark's calendar, nothing softer.
- Until the first one exists, report "no booked calls yet". Never compute or imply a rate from zero.
- Hourly value is Mark's number. Use the placeholder `[HOURLY]` until he sets it.

## Preflight: before ANY step that touches the outside world

Stop at the first "no". Each "needs approval" is a fresh, specific yes from Mark (CLAUDE.md approval list).

1. **Platform terms.** Is this collection method allowed by the source's terms? If not, stop and flag it.
   - Meta Ad Library: browse by hand only.
   - LinkedIn, Google Maps, Indeed: no scraping.
   - Meta/LinkedIn/X: no logged-in automation.
   - Permits: city open-data APIs.
   - Reviews: official APIs only.
2. **Spend.** Does it cost money or paid credits? If so, it needs approval.
3. **Contact.** Does it contact a prospect (call, DM, email, form link)? If so, it needs approval and lead-by-lead release. Also confirm:
   - sender identity (OROVA + Mark)
   - a working opt-out
   - DNC/suppression checked
   - calls in local hours
   - no artificial voice to cell numbers without consent
   - the demo number absent from all copy (ADR-0018)
4. **Truth.** Does the copy contain any client, result, statistic, price, trial, urgency or guarantee that isn't verified? If so, remove it or use a `[PLACEHOLDER]`.
5. **Data home.** Leads enter only through `POST /api/leads/import-csv` (defaults to Research Hold), using `scripts/templates/meta_ad_library_leads.csv`.
   - Never start a second lead sheet.
   - Never commit lead rows, phones, emails or Sheet IDs to git or the vault.

## Per-experiment protocol

| Exp | Do | Output | Kill threshold |
|---|---|---|---|
| D Presale | Use `vault/90-docs/plans-and-prompts/presale-offer-2026-11-29.md`; Mark fills placeholders and asks ≤20 released leads | Forms signed / asks completed, per cell | <2 forms after 20 asks → rework offer |
| A Ad Library | Mark/VA browses by hand per cell; fill the CSV template incl. `ad_url`, `ad_start_date`, `ad_library_checked_on` | CSV → import → Research Hold | 0 booked after 30 reached |
| B Signals | Pull permits from city open-data APIs (host must be allowed in the env); add as evidence, extend `score_lead_icp`, don't build a parallel scorer | Signal-scored cohort vs registry cohort | No reply-rate lift after 2 cohorts of 20 |
| C Competitors | Use the `competitor-profiling` skill; Observed / Inferred / Implication; dated entries in `vault/20-ops/sessions/*-competitor-log.md` | Weekly dated entry | Nothing actionable after 3 entries |
| E Content | Draft only, to `social/CAPTION_STYLE.md`; Meta "AI info" label on photorealistic AI media | Drafts for Mark | No ICP inbound DM after 8 posts |
| F Prompt test | Same real task, standard prompt vs "goal behind the task" prompt; Mark judges | Verdict + why | One-off |

## Reporting

Write a dated note to `vault/20-ops/sessions/`. For each cell give:
- reached
- replies
- forms
- booked calls
- cash
- hours
- cost per booked call (or "no booked calls yet")
- the kill-threshold status

Then give exactly one next action. State each result's level: drafted → approved → sent → replied → booked.

## Related skills

`competitor-profiling`, `reverse-engineer-marketing` (public signals only; Funnel Hack mode needs approved budget), `customer-research`, `prospecting`, `cold-email` (reference only; cold email is closed, ADR-0021), `sales-intelligence`, `social`.
