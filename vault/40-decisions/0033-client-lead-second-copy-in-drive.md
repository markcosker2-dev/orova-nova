---
name: adr-0033-client-lead-second-copy
description: Each client lead is copied to its own Drive file at once and replayed after a restart
type: decision
created: 2027-01-02
status: active
---

# ADR-0033: a second, immediate copy of client leads

**Context.** Client leads lived only in SQLite on a disk that a restart wipes, with an hourly Drive snapshot. Mark (2 Jan): lead storage must be durable with no avoidable one-hour loss window, a backup alone is not enough, and no paid infrastructure.

**Decision.** `app/client_engine/durable.py` writes one small JSON file per client lead to the `OROVA_CLIENT_LEADS` Drive folder on every change, before Meta is told the lead arrived (a failed write answers 503 so Meta retries). At boot the files are replayed over the restored database, newest change winning; hourly, missing ones and failed writes are retried. Deleting a lead removes its file permanently and leaves a tombstone with no personal data (the opt-out entry only, if the person had opted out).

**Why not a new abstraction elsewhere.** The event log does not exist reliably in production and the snapshot is hourly. Drive is already the backup store, so this adds no service or credential. Google Sheets was the alternative; it is a projection of OROVA's own prospects, and client leads must stay separate per client.

**Deletion and backups (Mark, 2 Jan).** Database backups are kept indefinitely, so a deleted person would have stayed in them. Each snapshot is now stripped of every client lead that has its own file, and vacuumed, before upload. One file per person in Drive is therefore the only Drive copy, and deleting it is checked by asking Drive again, the bin included. The cost: those leads no longer have a backup-snapshot copy as well, only the disk and their file. If the files can't be read at boot, leads are missing until the hourly retry. `GET /api/client-engine/backup-check` counts client rows in every database backup.

**Limits.** SQLite is still what Nova reads. The copy depends on the same Google sign-in as the backups; if that has expired, the owner is warned on each lead. Client settings are not copied; saving them triggers a backup. Move to a hosted database if client volume grows.
