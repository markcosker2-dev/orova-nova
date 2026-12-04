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
- **ADR-0028: declare Housing when in doubt** on client repair/remodel ads (Mark's yes to handoff decision 1). [[META_ADS_PLAYBOOK]] §2 and §7 and [[09-first-client-delivery]] now state the default. Status: committed.
- **`orova-dm-outreach-voice` skill** (claude.ai account skill, not in git): rewrite proposed with no demo number, one detail + one question + "— Mark, OROVA", single CRM (Mark's yes to decision 2). Status: proposed; Mark saves it on claude.ai.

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
