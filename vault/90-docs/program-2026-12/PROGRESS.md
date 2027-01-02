---
name: program-2026-12-progress
description: Living state of the 3 Dec 2026 autonomy program. Read this first to resume after a context reset
type: doc
created: 2026-12-03
status: active
---

# Progress: OROVA autonomy program

Plan: [[PLAN]] · Changes: [[CHANGELOG]] · Branch: `claude/affectionate-fermi-3bgi1v`

## Done
- 2027-01-02: sales kit matched to Mark's four-week plan, and an outreach tracker with decision rules built. Same day: cost wording, no exclusivity promise, lead groups, start bands, opt-out sentence, no-interest reply, Friday 8 Jan checkpoints the lead-checking question and a one-page phone guide for replies added, then call hours and the one follow-up rule. Kit frozen until a real conversation shows a gap. [[2027-01-02-sales-kit-and-outreach-tracker]]
- 2027-01-02: critical documents updated (operating brief, active context, commercial terms, architecture); PR 343, merged 2 Jan with [skip render] on Mark's OK. [[2027-01-02-critical-docs]]
- 2027-01-02: server freeze on manual "run lane" (B-06) fixed with tests; merged and live 2 Jan (PR 341). [[2027-01-02-server-freeze-fix]]
- 2027-01-02: one offer, price, refund rule and target customer across Nova (audit B-03); tested; merged and live 2 Jan (PR 341). [[2027-01-02-business-facts]]
- 2027-01-02: outbound permission gate widened (audit B-07); PR 338 merged with [skip render]. [[2027-01-02-outbound-gate]]
- 2026-12-25: NAMES reel made with the "Illusion of Novelty" steps, approved by Mark and scheduled for 6 Jan. Its style and script are now the default for all new videos (reel skill updated). [[2026-12-25-novelty-reel]]
- 2026-12-24: full service and business audit done; wording fixes applied to the offer, agreement, call guide and Nova's facts on Mark's yes. [[2026-12-24-service-and-business-audit]]
- 2026-12-24: Nova's answers now say OROVA has never signed a client (Mark); retired prices and AWS leftovers removed; new test guards the claim. Live 31 Dec (PR 331, 404 leads). [[2026-12-23-github-audit]]
- 2026-12-23: GitHub audit; AI-caller, webhook, learning-job and service-area faults fixed with tests (PR 321, merged 23 Dec with Mark's OK). Leftovers (second calling path, request limit, unused scripts) plus PRs 323-326 went live the same evening in PR 327. [[2026-12-23-github-audit]]
- 2026-12-23: Mark approved a small demo-number test (only after a prospect says yes, 10 practice calls first, ends 31 Jan). Setup guide ready; line not set up. [[2026-12-23-ai-voice-agent-plan]]
- 2026-12-23: reel order changed on Mark's choice: SWAP posts 24 Dec, corrected POOL 27 Dec, other four back to drafts. QUOTE (30 Dec) and GATE (2 Jan) approved by Mark and scheduled. [[2026-12-23-instagram-audit]]
- 2026-12-23: sales training kit (call guide, replies, practice calls). [[2026-12-23-sales-training-kit]]
- 2026-12-23: leaving terms changed to 14 days' notice after month one (Mark's decision) in the offer, agreement, sales kit and Nova's facts; no refunds in any month. [[2026-12-23-business-audit]]
- 2026-12-23: business and pricing audit done (docs only); three out-of-date price notes now carry a warning. Recommendations wait for Mark. [[2026-12-23-business-audit]]
- 2026-12-23: Instagram audit, growth plan and ten reel scripts written; nothing posted or changed. [[2026-12-23-instagram-audit]]
- 2026-12-22: six punch-look reels scheduled to auto-post (Dec 24 to Jan 9, 23:00 SGT). [[2026-12-22-storytelling-reels]]
- 2026-12-22: Claude Opus 5.6 check: only `diagnose_ai.py` calls Claude; migrated in a draft PR (not merged). [[2026-12-22-opus-5-6-migration]]
- 2026-12-22: six held reels: storytelling look rejected by Mark; rebuilt in the 19 Dec punch look with stronger openings, saved as Metricool drafts. Awaiting Mark's review. [[2026-12-22-storytelling-reels]]
- 2026-12-23: AI council run and three-client plan written (roadmap, 30 days, daily checklist, risks). Recommendations only; nothing sent or spent. [[2026-12-23-council-plan-three-clients]]
- 3 Dec: plan written ([[PLAN]]).
- 3 Dec: Phase 1, slice 1. Test baseline: **1,840 passed, 1 skipped**. [[ARCHITECTURE]] written from the code; the root-script inventory is in it (§8).
- 3 Dec: Phase 1, slice 3. Idempotency audit done ([[AUDIT]]). Call lanes could re-dial after a crash (A2). That's mitigated by single-use approvals and the $0 mode, and it **must be fixed before `CALLS_AUTOPILOT=1`**. Email paths are OK.
- 3 Dec: Phase 1, slice 2. **Global kill switch** built, with 12 new tests (**1,852 passed, 1 skipped**). Code PR open; it waits for Mark's OK before merging, since merging deploys.

- 3 Dec: **kill switch live-verified in production** (build 6d816c2).
- 3 Dec: Phase 4. Research report plus [[META_ADS_PLAYBOOK]] written. Still to do in Phase 4: the draft-only ads skill. Client ad-account checklist **done** (doc 09 §1.5).

- 4 Dec: audit A2 (call lanes could re-dial after a crash) **fixed: merged (#252) and deployed**. Both call lanes claim a lead as `Calling` before dialling ([[AUDIT]]).
- 4 Dec: Phase 1, slice 4. **One-command setup and dry-run harness** built: `scripts/setup.sh`, `scripts/run_dry.sh`, `scripts/dry_run.py`, `tests/test_dry_run_harness.py`. All 10 scheduled lanes run 3 ways (as scheduled, forced past the $0 skip, kill switch on) against a temp DB with the network blocked: **0 prospect sends**. Pushed with a draft PR; merging waits for Mark's OK.
  - Harness finding 1: with fewer than 20 leads, the hunt lane's California niches have no registry and fall back to **scraping Google Maps HTML** (`_source_google_maps` in `lead_gen_v3.py`), which CLAUDE.md forbids. **Removed 4 Dec** (Mark asked for findings to be acted on); in the same PR as the harness, which waits for Mark's OK to merge.
  - Harness finding 2: the reply lane, when it can't list AgentMail inboxes, tries to **create** one (`POST /v0/inboxes`) on every 5-minute pass. Not a send; worth a look.
- 4 Dec: setup + harness + Maps removal **merged (#254) and deployed** with Mark's OK. Make removed (#255), ADR-0028 (#253), vault notes (#251) and reel lessons (#256) merged the same day. Session note: [[2026-12-04-deploys-cleanup-and-lead-magnets]].
- 4 Dec: missed-leads calculator lead magnet (keyword LEAK) **merged (#257)** with Mark's OK; Drive backup 10:19 UTC checked first.
- 10 Dec: **new-shop lead finder** for Nova built (PR #267, merged 10 Dec with Mark's OK after the 14:26 UTC Drive backup). 16 new tests; full suite 1,951 passed; `run_dry.sh` PASS with 13 lanes. CodeQL flagged the registry phone in website-resolver logs; fixed in the same PR. Session note: [[2026-12-10-new-shop-finder]].
- 10 Dec: **deploy safety** (Mark: "make it safe"). Docs/vault/social-only commits no longer redeploy (Render build filter + workflow `paths-ignore`); a boot that fails its Drive restore is marked degraded and can't overwrite the good backup; restore retries Drive; backups hourly; public `/health` shows backup freshness and `scripts/predeploy_check.py` is the pre-merge check. Merged (#270) and deployed with Mark's OK; live /health verified (build 2f0bf2b, not degraded). [[2026-12-10-deploy-safety]]
- 10 Dec: new-shop finder now also appends picks to the CRM "Outreach Ready" tab and syncs Status on /sent and /replied (follow-up PR; merging redeploys, so it needs Mark's OK + a fresh Drive backup).
- 22 Dec: **overnight audit** fixes in one PR (includes #275, #276, #277), waiting for Mark's OK to merge. Correction: docs-only merges still redeploy, because the Render build filter is not applied. [[2026-12-22-overnight-audit]]
- 22 Dec: **client sources and cold email** researched (docs only, nothing sent). Ranking waits for Mark. [[2026-12-22-client-sources-and-cold-email]]

- 22 Dec: **Nova lead rating** faults from the ads test fixed with tests; merge waits for Mark's OK. [[2026-12-22-nova-lead-rating-fix]]

## In progress
- (none)

## Blocked
- (none yet)

## Next
1. Share the calculator link and render the LEAK reel. Each deploy needs his own OK plus a fresh Drive backup checked first.
2. Phase 1, slice 5: security and compliance pass (the unused root scripts were removed 23 Dec).

## Decisions made
- 3 Dec: program docs live in `vault/90-docs/program-2026-12/`, not the repo root (CLAUDE.md).
- 3 Dec: code PRs wait for Mark's explicit OK before merging, because Render auto-deploys `main`.
- 4 Dec (Mark): every deploy needs **his own** OK (not relayed) and a fresh Drive backup (`nova_backup_*.db`) checked first.
- 4 Dec: Agent Reach rejected (its social channels reuse login cookies, against platform terms and CLAUDE.md).
- 3 Dec: no demo number and no Google Maps lists, overriding the mission text (ADR-0018 and CLAUDE.md).
- 4 Dec (Mark): client repair/remodel ads declare Meta's Housing special ad category when in doubt ([[0028-declare-housing-special-ad-category-when-in-doubt|ADR-0028]]).
- 4 Dec (Mark): the account skill `orova-dm-outreach-voice` is rewritten so cold DMs never carry the demo number (ADR-0018); Mark saves the new version on claude.ai.

- 10 Dec: content pivot to faceless, voiced physics reels (Kokoro voice, HTML/Canvas engine); schedule rebuilt (IG/FB to 21 Dec, LinkedIn via Buffer to 23 Dec); lead-magnet refresh open as #265; lead-finding lessons recorded. Details: [[2026-12-10-content-directive-voiced-reels-and-lead-finding]].

- 17 Dec: vault tidy. `90-docs/` loose notes sorted into `runbooks/`, `handoffs/`, `audits/`, `plans-and-prompts/`; archive files renamed to plain kebab-case; no content changed, nothing deleted. Map: [[2026-12-17-vault-tidy-map]].

- 17 Dec: current-state snapshot recorded (focus, pricing, Nova PRs #278-#292, first-client decisions, DM and content schedule). Docs only. See [[2026-12-17-orova-current-state]].

- 18 Dec: IG keyword method (free autocomplete + comments + transcripts) and the 4-tutorial script system (`social/reel-brain/`). 12 draft scripts in project files; nothing posted. See [[2026-12-18-ig-keywords-and-tutorial-methods]].
- 2026-12-19: IG page system (promise, skeleton, hooks, checklist) and v3 rebuild of all 9 queued reels, swapped in Metricool Dec 19-27 (Mark's ask). See [[2026-12-19-ig-page-system-v3-reels]].
- 2026-12-18: 9 punch reels (AD FIX #2-#6, #8-#11) re-rendered with in-frame text fix and scheduled in Metricool Dec 22 to Jan 12 (Mark's yes).
- 18 Dec: Instagram search keyword research done read-only in Mark's browser (one-off exception he approved); hashtag counts and caption keyword picks recorded. See [[2026-12-18-instagram-search-keywords]].
- 17 Dec: reel growth research started (own IG reel numbers dissected, research tool limits, Mark kept 2-3 reels/week; weekly read-only research Mon + dissection Fri). Nothing posted or scheduled. See [[2026-12-17-reel-growth-research]].
- 18 Dec: example reel "Is $150 a lead worth it?" (pool builders) built from the research; in project files reel-research/example-reel/, not scheduled.
- 18 Dec: example reel v2 (contrarian hook, counting numbers, drawn pool); KERSIV research prompt written for Mark.
- 18 Dec: 5 scheduled reels rebuilt in punch style, each with its own voice/beat/accent (reel-research/punch-v6); Metricool swap awaits Mark.
- 22 Dec: first punch reels reviewed (skip 77-85%, reach falling with daily posting); fixes proposed, schedule unchanged.
- 2026-12-22: ads test done (docs only): signed client to live campaign mapped, sample campaign built for a made-up remodeler, scored against Meta's pages (8 of 14 right). Four lead-rating faults in Nova found, not fixed. See [[2026-12-22-ads-test]].
- 22 Dec: 5 prospect firms picked from Austin permits and one DM drafted each (project files; nothing sent). See [[2026-12-22-five-firms-and-dms]].
- 22 Dec: **pull request cleanup**: 5 outdated PRs closed, the rest combined into PR 306 (merge approved by Mark, after a backup check), 12 repo skills removed. [[2026-12-22-pr-backlog]]
- 22 Dec: marketing-intelligence system stage 1 (PR #301, draft): resumable transcript pipeline with tests, register of 31 sources (all blocked from the cloud), architecture, Meta API + safeguards specs, roadmap, ADR-0030. See [[2026-12-22-marketing-intel-system]]. Later: 30 transcripts pulled, knowledge base from 17 videos and 5 skills added (draft PR 301).
- 22 Dec: marketing intelligence, second pass: 30 of 31 sources covered (5 long courses gap search only), knowledge base extended.
- 22 Dec: reviewed a third-party Meta ads plugin for Mark; not installed; four general ideas added to our skills and specs. See [[2026-12-22-external-meta-ads-pack-review]].
- 22 Dec: made the seven missing reel comment sheets and replies (`social/lead_magnet/reel_sheets/`); nothing posted or sent. See [[2026-12-22-reel-comment-sheets]].
- 22 Dec: Meta ads connector connected; sample campaign staged as an unpublished draft (campaign and ad set; no ads, nothing spent). See [[2026-12-22-ads-test]].
- 22 Dec: rebuilt the three sample remodeling ads and lead form from the ad videos, with mockups and a source per choice; nothing published. See [[2026-12-22-sample-ads-v2]].

- 23 Dec: prospecting workstream (mission to 3 clients): ranked list and DMs in project files; nothing sent. See sessions/2026-12-23-prospect-sourcing.
- 23 Dec: AI caller plan (docs only): Retell kept, Vapi as backup, three scripts role-played in text, ADR-0031 proposed. No calls, accounts or spend. See [[2026-12-23-ai-voice-agent-plan]].
- 23 Dec: audit fixes (PR 299) live-verified: shop finder stored 5 leads plus 5 needs-contact, backups hourly. Learning job still fails on a missing column. [[2026-12-22-overnight-audit]]
- 23 Dec: per-trade Meta ad playbooks, eight lessons and practice campaigns made for Mark; lead-form plan corrected (no ZIP on Housing ads). Nothing launched or spent. See [[2026-12-23-ads-playbooks]].
- 25 Dec: weekly reel dissection: punch reels skip 77-91% in 3s against a 67% earlier median; nothing posted or changed. See [[2026-12-17-reel-growth-research]].
- 30 Dec: SWAP and POOL reels skip 68% and 64% in 3s (punch week 77-91%); nothing changed.
