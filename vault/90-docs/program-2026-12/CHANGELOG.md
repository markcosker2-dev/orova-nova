---
name: program-2026-12-changelog
description: Changelog for the 3 Dec 2026 autonomy program, one entry per verified change
type: doc
created: 2026-12-03
status: active
---

# Changelog: OROVA autonomy program

Each entry records what changed, the evidence it works, and its status (local/tested → committed → merged → deployed → live-verified).

## 2026-12-04
- **Audit A2 call re-dial fix (#252):** merged and deployed 4 Dec ([[AUDIT]]).
- **Setup + dry-run harness, Google Maps scrape removed (#254):** merged and deployed 4 Dec.
- **Make removed (#255):** Retell → Make CRM forward deleted from `app/main.py`. Merged and deployed 4 Dec. Optional: delete `MAKE_CRM_WEBHOOK_URL` in Render.
- **Vault notes (#251), ADR-0028 (#253), reel lessons (#256):** merged and deployed 4 Dec.
- **Security upgrade:** confirmed live 4 Dec 07:56 UTC (build `77fa2d3`). Status: live-verified.
- **Missed-leads calculator (#257):** page, worksheet, PDF. Status: merged and deployed 4 Dec (Mark's OK).
- **ADR-0028: declare Housing when in doubt** on client repair/remodel ads (Mark's yes to handoff decision 1). [[META_ADS_PLAYBOOK]] §2 and §7 and [[09-first-client-delivery]] now state the default. Status: committed.
- **`orova-dm-outreach-voice` skill** (claude.ai account skill, not in git): rewrite proposed with no demo number, one detail + one question + "— Mark, OROVA", single CRM (Mark's yes to decision 2). Status: saved by Mark on claude.ai, 4 Dec.

## 2026-12-03
- **Program docs created:** PLAN, PROGRESS and this changelog. Status: committed.
- **Architecture map** written from the code ([[ARCHITECTURE]]). Status: committed.
- **Global kill switch:**
  - `kill_switch_engaged()` and `set_kill_switch()` in `app/core/hardening.py`: env `OROVA_KILL_SWITCH` or the runtime flag, failing closed on a read error;
  - wired into `_safe_job` (the backup lane is exempt), `trigger_retell_call`, AgentMail `send_outreach` and Gmail `send_email`;
  - `.env.example` documents it;
  - **evidence:** `tests/test_kill_switch.py` (12 passed), full suite 1,852 passed / 1 skipped, ruff gate and secrets check clean;
  - one regression test is now isolated from the kill switch so it still covers the $0 guard's own containment.

  Status: **merged (#248, approved by Mark) → deployed → live-verified 3 Dec 15:13 UTC** (`/health` build `6d816c26ca16`, Operational, db ok).
- **Review fix:** the AgentMail kill-switch check now runs before the provider-policy gate (Kilo review). It was unreachable, though no send was possible. New test; suite 1,853 passed.
- **Research (Phases 4 and 5):** 5 sourced research tracks plus the report [[Meta ads and outreach research]]. Status: committed.
- **[[META_ADS_PLAYBOOK]]**: account structure, naming, creative testing, weekly checklist, kill and scale rules K1–K5 / S1–S2, report template, compliance gates and measurement, all tied to the research table of rules. Status: committed.
- **Day-1 ad-account checklist** added to [[09-first-client-delivery]] §1.5; the Housing check is updated with the research. Status: committed.

## 2026-12-04
- **One-command setup** (`scripts/setup.sh`): Python 3.11+ check, `.venv`, the same deps CI installs, the secret scan, the knowledge check and the dry run; `--tests` adds the full suite, `--no-venv` uses the current Python. It never reads, creates or edits `.env` and never starts the app. Works in Git Bash on Windows.
- **Dry-run harness** (`scripts/run_dry.sh` → `scripts/dry_run.py`):
  - temp SQLite DB, `.env` never loaded, real keys scrubbed and fake provider keys set, so Nova's own gates do the holding;
  - every outbound request blocked at the socket, httpx and DuckDuckGo layers and judged: a prospect send fails the run; owner traffic (Telegram, Drive, Sheets), provider reads and other reads are listed;
  - lanes are read from the live schedule, so a new lane is covered automatically; each runs as scheduled, forced past `_safe_job`'s $0 skip, and with the kill switch on;
  - synthetic seed data only (`example.com`, 555-01xx), plus a fake CRM sheet with one `Approved` row; the worker clock is frozen inside calling hours;
  - reports policy flags (Google Maps, LinkedIn, Meta Ad Library traffic).
  - **Evidence:** run on 4 Dec: PASS, 10 lanes x 3 passes, 0 prospect sends; the forced pass reached the Retell and AgentMail chokepoints and both refused ($0 mode, provider policy); with the kill switch on, 9 lanes skipped and the backup ran. `tests/test_dry_run_harness.py`: 14 passed.

  - Review fixes: a lane that crashes now fails the run; kill-switch skips are read from the `[KILL] <lane> skipped` warning, not inferred; real credentials are scrubbed by name pattern (and `GOOGLE_APPLICATION_CREDENTIALS` points at a missing file); cleanup runs on failure too.

  Status: local/tested → committed → draft PR (branch `claude/project-thread-aix4r3`). Merge waits for Mark's OK.
- **Removed the hunt lane's Google Maps HTML scrape** (`_source_google_maps` in `app/skills/lead_gen_v3.py`). With fewer than 20 leads and no licence registry (every default niche is in California), the hunt fell back to scraping `google.com/maps`, which CLAUDE.md forbids. The dry-run harness caught it. The DuckDuckGo fallback stays. The SerpAPI Google Maps *API* source is untouched. A test keeps the scrape from coming back. Status: local/tested → committed → draft PR; deploys only when Mark merges.
