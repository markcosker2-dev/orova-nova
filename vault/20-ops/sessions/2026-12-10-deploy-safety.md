---
name: 2026-12-10-deploy-safety
description: Making Nova deploys safe from data loss on Render's free disk (build filters, protected backups, pre-merge check)
type: session
created: 2026-12-10
status: active
---

# Session: deploy safety (2026-12-10)

Mark: "fix that so its safe". Every merge to `main` redeploys Nova, Render's
free disk is wiped, and the database comes back only from the newest Drive
snapshot (`nova_backup_*.db`). Status: **merged (PR 270, 2f0bf2b) and deployed 10 Dec with Mark's OK; live-verified 14:29 UTC**.

## What was already in place (checked in code, not changed)
- Shutdown backup on SIGTERM (lifespan shutdown, 20 s cap; Dockerfile `exec uvicorn --timeout-graceful-shutdown 5`).
- Restore validates each snapshot with `PRAGMA integrity_check`, newest first, skipping corrupt ones.
- Boot "back online" Telegram note says what the restore did.

## What changed
1. **Fewer deploys.** `render.yaml` `buildFilter.ignoredPaths` and the same list as
   `paths-ignore` in `.github/workflows/render-deploy.yml`: `**/*.md`, `vault/**`,
   `tests/**`, `.github/**`, `.claude/**` and social media folders. `social/lead_magnet/`
   (served at `/get/<keyword>`) still deploys. The image already excluded these
   (`.dockerignore`), so skipping them changes nothing at runtime. A test keeps
   the two lists identical. Commit messages with `[skip render]` also skip a deploy.
2. **A failed restore can no longer poison the backup.** Before: Drive blip at boot,
   so Nova started from Sheets (leads only), and the next hourly or shutdown backup
   uploaded that thin DB as the newest `nova_backup_*`, which the next deploy
   restored. Now the boot is marked **degraded**: its backups go to
   `nova_degraded_*` (kept, never auto-restored), `/health` says `Degraded`, and the
   Telegram note tells Mark not to merge. A later successful `/restore` clears it.
3. **Restore retries Drive** 3 times before giving up (one network blip used to
   skip straight to Sheets).
4. **Backups hourly** (worker lane 3 h → 1 h, scheduler loop 12 h → 1 h). An
   unchanged DB is not re-uploaded, only marked as confirmed. `/backup` in
   Telegram always forces a fresh upload.
5. **Pre-merge check without the dashboard key.** Public `/health` now has a
   `backup` block (timestamps and booleans only, no error text).
   `python scripts/predeploy_check.py` passes only if a backup was confirmed in
   the last 90 min and the boot is not degraded. Exit 0 safe, 1 not safe, 2 unknown.

## Verified
- 1953 passed, 1 skipped (full suite); 17 new tests in `tests/test_deploy_safety.py`.
- `scripts/run_dry.sh` PASS (0 prospect sends); secrets and knowledge gates OK; CI ruff gate OK.

## Deploy (10 Dec)
- Backup checked first: nova_backup_20261210T140836Z.db. CI green, merged 14:25 UTC.
- Live /health 14:29 UTC: build 2f0bf2b45e42, db ok, backup.degraded false, last_verified_at 14:25:57 (the boot restored from Drive).
- The old instance's shutdown backup landed at 14:26:02, after the new one had restored: the hand-over gap below, seen live. Same file size, so likely nothing was lost.
- Telegram boot note: not read from the cloud session.
- DB host decision: stay on Drive backups for now (Mark: "do whats best"); revisit before client #1.

## Still open
- [ ] **Build filters in render.yaml only apply if the service is Blueprint-synced.**
  If it was created by hand, Mark sets the same list in Render → orova-nova →
  Settings → Build Filters (Ignored Paths). Not checked (no Render access from cloud).
- [ ] Residual risk: during a zero-downtime deploy the new instance restores before
  the old one stops, so writes in that hand-over minute exist only in the old
  instance's shutdown snapshot (leads are also in Sheets). Only a persistent
  database closes this.
- [ ] Real fix, needs Mark: free persistent DB (option offered on the PR thread).
