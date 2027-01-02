---
name: session-2027-01-02-client-rehearsal
description: Claude Code session, fake-client rehearsal
type: session
created: 2027-01-02
status: done
---

# Session: fake-client rehearsal (2 Jan 2027)

## What changed
- Added `scripts/client_rehearsal.py` (offline, throwaway database).
- Added [[12-client-rehearsal]], [[13-client-onboarding-checklist]], [[14-weekly-report-template]].
- Then, on Mark's yes the same day: the delivery fixes in draft PR 344 ([[0033-client-lead-second-copy-in-drive]]). No live system or settings touched.

## Why
Mark's 2 Jan decision 8: the delivery must-haves are tested before a client goes live.

## Follow-ups

- [ ] Mark to decide on merge and deploy of PR 344 (health and verified backup first)
- [ ] Real Meta test lead and real Drive copy (needs Mark)

## Deleted leads and old backups (later on 2 Jan, Mark's decision 3)

- Database backups now leave out every client lead that has its own Drive file, so deleting that file removes the person from Drive.
- Deleting a lead now checks the Drive file is really gone; added delete-all for the end of an agreement and a read-only check of old backups.
- Not tested on real Drive. The 30-day deletion promise is not fulfilled until it is (test steps in `vault/90-docs/orova/12-client-rehearsal.md`).
- Mark: PR 344 stays unmerged until storage and deletion pass on the real Drive with made-up data. Built `scripts/drive_deletion_test.py` for that (own test folders only); passes against an in-memory Drive, not yet run on real Drive.
- Readiness audit found: rehearsal script crashed at step 6 (fixed, now run by a test), and the client report's time-to-first-reply figure was wrong for batch or hand entry (removed from the report text).
