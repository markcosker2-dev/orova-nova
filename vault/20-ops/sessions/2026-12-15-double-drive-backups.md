---
name: 2026-12-15-double-drive-backups
description: Why Nova saved two Drive backups every hour from 10 Dec, and the one-timer fix
type: session
created: 2026-12-15
status: active
---

# Session: double Drive backups (2026-12-15)

Mark: "perfect fix it". Status: **committed on branch `fix/one-backup-timer`,
PR open, not merged, not deployed**. Deploy still needs Mark's own OK and a
fresh backup check (`scripts/predeploy_check.py`).

## What changed

- `app/main.py` no longer starts `vault_scheduler_loop`; the function is gone
  from `app/skills/vault_skill.py`. The worker's Lane 5 (`cloud_backup_job`,
  hourly) is the only backup timer. The shutdown flush, `/backup` and the
  dashboard still call `backup_database()` directly.
- No lock around backups: a first version added one, but CI showed the
  existing concurrency tests rely on overlapping backups running side by side
  (and a lock could make the 20 s shutdown flush wait on a lane upload).
- `scripts/find_duplicate_backups.py`: lists the earlier file of each pair of
  `nova_backup_*` files saved under 90 s apart (dry run). `--trash` moves them
  to the Drive bin (restorable for 30 days). Needs Nova's Drive OAuth env vars.
- Tests: one backup job scheduled; the duplicate finder keeps the later copy and never the newest.

## Why

PR #270 (10 Dec) set both timers to hourly: `vault_scheduler_loop` 12h -> 1h
and Lane 5 3h -> 1h. Before, they collided only every 12 hours (a pair at
about 01:3x and 13:3x UTC). After, Drive got a pair every hour, seconds apart.
The unchanged-DB skip didn't catch the second run because the database
changed in between. Drive (read 15 Dec): 210 files since 10 Dec 15:00 UTC,
103 of them second copies, about 59 MB.

## Follow-ups

- [ ] Mark: merge and deploy (own OK + fresh backup check).
- [ ] Optional: run `scripts/find_duplicate_backups.py`, then `--trash`.
- [ ] Pruning is off (`BACKUP_PRUNE_ENABLED`), so the folder keeps growing
      (about 14 MB a day after this fix). A retention rule is Mark's choice.
- [ ] No backups 11 Dec 20:45 to 12 Dec 07:47 UTC. Not checked why.
- [ ] Tests not run locally in this session (deps not installed); CI runs them.
