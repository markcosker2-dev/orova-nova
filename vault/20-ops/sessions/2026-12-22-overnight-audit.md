---
name: 2026-12-22-overnight-audit
description: Overnight audit of Nova, the offer docs, the lead sheet and the schedules, with what was fixed and what waits for Mark
type: session
created: 2026-12-22
status: active
---

# Overnight audit, 22 Dec 2026

Mark asked for a full audit and fixes while he slept. Reels and Metricool were a separate thread. Nothing was sent, posted, merged or deployed.

## Fixed in the pull request (local/tested, not merged)
- **New-shop finder stored nothing 16 to 20 Dec.** It read only the newest 200 licences per window and filtered trades afterwards, so it re-read the same used-up rows. It now asks L&I for target-trade names, reads further pages, retries outages and takes the windows in turn. Checked against the live public dataset: 462 Seattle-area shops in the 6-18 month window match HVAC, pool, builder or remodeler words.
- **Roofing is off by default** in the finder (15 Dec decision). `NEW_SHOP_TRADES` switches it back on.
- **Telegram reports are retried.** The 21 Dec weekly plan was lost to one timeout with no reason logged.
- **The learning job crashed every 6 hours** ("no running event loop"). Now scheduled correctly.
- **The enrichment web client** was shared across event loops, the same fault as PR 288. Each loop now gets its own.
- **Made-up claims removed** from the proposal, follow-up, cold-email and copywriting tools: past clients, "15+ leaders", a 12% reply rate, money-back guarantees, three unapproved price tiers. `tests/test_no_fabricated_claims.py` keeps them out. The proposal tool reads the founding offer from `knowledge/`.
- **business_context.json** now matches the 15 Dec customer list, and the "1-month trial" line is gone.
- **Includes PRs 275, 276 and 277**, so one deploy covers all four.

## Corrections to older notes
- **Docs-only merges DO redeploy Nova.** The deploys for #292, #293, #297 and #298 were all docs commits. render.yaml's `buildFilter` is not applied to the service, so it has to be set in Render under Settings > Build Filters. Until then every merge needs the backup check.

## Waiting for Mark
- Merge OK for the pull request, with a fresh backup check first.
- Build Filters in Render, and whether to suspend the old `orova` service.
- The answers to "am I your first client?" and "can I see proof?". The July script says there were earlier clients and points to a privacy policy. The December offer page and call script say OROVA is new. The July owner rule was left unchanged.
- Suggestions in the pricing terms, the service agreement and the 30-day plan (weekly report, client sends follow-ups and books, new dates).

## Not verified
- `/health` and GitHub security alerts could not be read from this environment. Render's logs, metrics and the Drive backups were read instead.
- An "Event loop is closed" line at 21 Dec 01:04 UTC came from an HTTP client being cleaned up after a job had finished. It did not stop any work. Most likely an AI client; not reproduced.
- The lead scorer still gives plumbing, electrical and roofing names full trade points. Left alone because changing it re-ranks stored leads.

## Checks
See the pull request for the final test count. `run_dry.sh` PASS with 0 prospect sends.

## Deployed and live-verified (checked 23 Dec)
- PR 299 merged and deployed 22 Dec 04:16 UTC on Mark's go. Restored from the 03:31 UTC backup, 392 leads clean.
- **Shop finder works:** the 23 Dec 7:30 AM run checked 795 licences and stored 5 shops with contact details plus 5 on the Needs contact tab.
- **Backups:** one per hour, as intended. No Telegram send failures logged.
- **Learning job, second fault:** the event-loop crash is gone, but every run now fails with `no such column: success_metric`. `learned_patterns` has no such column, so the job cannot work as written. Harmless to the rest of Nova. Recommended fix: stop scheduling it.
- Later merges (up to PR 310) redeployed Nova; the checks above cover them.
