---
name: 2027-01-02-server-freeze-fix
description: Audit B-06 fixed on a branch; manual "run lane" no longer freezes Nova
type: session
created: 2027-01-02
status: active
---

# Server freeze fix (audit B-06)

**State 2 Jan 2027:** merged (PR 341, `9b47499`) and deployed 3:20 PM Manila. After restart: /health Operational, database restored from the pre-merge backup, no warnings beyond the usual missing-config notice. The run-lane button has not been pressed on the live server.

- **Cause:** the manual "run lane" endpoint waited on the same event loop that had to run the job, so the server stalled for 120 seconds, answered with an error, and then ran the job anyway. Lanes 5-9 hit the same wait inside their own job wrapper.
- **Fix:** manual lanes run on their own thread, like scheduled ones. A second press is refused while a manual run of that lane is going. The kill switch now blocks manual lanes too (backup excepted). `_run_async` raises instead of blocking a running loop.
- **Proof:** on the old code the server was silent for 120.1 s; on the new code 0.1 s. Full suite 2,323 passed, 1 skipped (2,325 combined with PR 340).
- **Not changed:** a manual run can still overlap a scheduled run of the same lane, and manual runs skip the $0-mode lane holds (lane 8 excepted), both as before.
- **Before merge:** Mark's OK, Nova confirmed healthy, fresh backup verified.

## Combined deployment (2 Jan, after Mark's decisions)

PR 341 now also carries PR 340 (one offer and target), so one merge means one restart. Only the top entries of `active-context.md` and `PROGRESS.md` conflicted; both kept.

**Rollback:** in Render, roll back to the last good deploy; or revert the merge commit (`git revert -m 1`), which redeploys. Either restarts Nova, so take a fresh verified backup first. Neither change alters the database schema.

Rolling back in the Render dashboard turns auto-deploy off (render.com/docs/rollbacks); turn it back on after the fix. Last good deploy on 2 Jan: commit `9210312` (PR 331).
