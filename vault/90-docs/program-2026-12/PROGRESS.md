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
- 3 Dec: plan written ([[PLAN]]).
- 3 Dec: Phase 1, slice 1. Test baseline: **1,840 passed, 1 skipped**. [[ARCHITECTURE]] written from the code; the root-script inventory is in it (§8).
- 3 Dec: Phase 1, slice 3. Idempotency audit done ([[AUDIT]]). Call lanes could re-dial after a crash (A2). That's mitigated by single-use approvals and the $0 mode, and it **must be fixed before `CALLS_AUTOPILOT=1`**. Email paths are OK.
- 3 Dec: Phase 1, slice 2. **Global kill switch** built, with 12 new tests (**1,852 passed, 1 skipped**). Code PR open; it waits for Mark's OK before merging, since merging deploys.

- 3 Dec: **kill switch live-verified in production** (build 6d816c2).
- 3 Dec: Phase 4. Research report plus [[META_ADS_PLAYBOOK]] written. Still to do in Phase 4: the draft-only ads skill. Client ad-account checklist **done** (doc 09 §1.5).

## In progress
- Phase 1, slice 4: `scripts/setup.sh` and the `run_dry.sh` dry-run harness.

## Blocked
- (none yet)

## Next
1. Phase 1, slice 5: move the root scripts to `scripts/legacy/`, then the security and compliance pass.

## Decisions made
- 3 Dec: program docs live in `vault/90-docs/program-2026-12/`, not the repo root (CLAUDE.md).
- 3 Dec: code PRs wait for Mark's explicit OK before merging, because Render auto-deploys `main`.
- 3 Dec: no demo number and no Google Maps lists, overriding the mission text (ADR-0018 and CLAUDE.md).
- 4 Dec (Mark): client repair/remodel ads declare Meta's Housing special ad category when in doubt ([[0028-declare-housing-special-ad-category-when-in-doubt|ADR-0028]]).
- 4 Dec (Mark): the account skill `orova-dm-outreach-voice` is rewritten so cold DMs never carry the demo number (ADR-0018); Mark saves the new version on claude.ai.
