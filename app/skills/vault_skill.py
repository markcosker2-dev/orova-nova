"""
vault_skill.py — OROVA Survivability Layer
Periodic + on-demand backup of nova.db to Google Drive.
Restore command pulls latest snapshot back to disk post-redeploy.
"""

import asyncio
import base64
import hashlib
import io
import json
import logging
import os
import shutil
import sqlite3
import threading
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from app.core.database import DB_PATH

# Note: These imports require google-api-python-client and google-auth
try:
    from google.oauth2.credentials import Credentials
    from google.oauth2 import service_account
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaIoBaseUpload, MediaIoBaseDownload
except ImportError:
    logger = logging.getLogger(__name__)
    logger.warning("⚠️ Google Drive API dependencies missing. /backup and /restore will be disabled.")

logger = logging.getLogger(__name__)

# ── Settings & Paths ──
DRIVE_FOLDER = "OROVA_BACKUPS"
BACKUP_PREFIX = "nova_backup_"
# Snapshots taken while this boot is DEGRADED (see set_degraded) are uploaded
# under this prefix instead. restore_latest() only reads BACKUP_PREFIX, so a
# thin or empty database can never become "the newest backup" and overwrite
# the good one on the next deploy. The degraded copies are kept, not dropped.
DEGRADED_PREFIX = "nova_degraded_"
KEEP_N = 5
# Hourly (was 12h, 2026-12-10). An unchanged database is not re-uploaded (see
# _backup_database_sync), so the cost of a short interval is one local hash.
BACKUP_INTERVAL_SECONDS = 3600
# Attempts at reaching Drive during a boot restore before giving up. One
# network blip used to send every deploy straight to the leads-only Sheets
# fallback.
RESTORE_ATTEMPTS = 3
RESTORE_RETRY_DELAY_S = 2.0

# ── Backup state (process-wide; the worker thread and the API loop share it) ──
# Public through /health as timestamps and booleans only, never error text, so
# a pre-merge check can confirm a fresh backup without the dashboard key.
_state_lock = threading.Lock()
_state = {
    "last_ok_at": None,        # last upload that succeeded (ISO UTC)
    "last_verified_at": None,  # last time Drive was confirmed to hold the current DB
    "last_filename": None,
    "last_attempt_ok": None,
    "last_sha256": None,
    "degraded": None,          # reason string when this boot must not overwrite backups
}


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def set_degraded(reason: str | None) -> None:
    """Mark this boot as one whose database must not replace the good backup.

    Set when the boot could NOT adopt a Drive snapshot although Drive holds
    (or may hold) one: the database is then empty or Sheets-only, and the old
    behaviour uploaded it as the newest nova_backup_*, which the next deploy
    restored. That turned one failed restore into permanent loss of the DM log
    and learning data. Cleared by a later successful restore."""
    with _state_lock:
        _state["degraded"] = reason


def is_degraded() -> bool:
    with _state_lock:
        return bool(_state["degraded"])


def backup_status() -> dict:
    """Snapshot of backup state that is safe to expose publicly."""
    with _state_lock:
        return {
            "last_ok_at": _state["last_ok_at"],
            "last_verified_at": _state["last_verified_at"],
            "last_attempt_ok": _state["last_attempt_ok"],
            "degraded": bool(_state["degraded"]),
            "interval_s": BACKUP_INTERVAL_SECONDS,
        }

def _get_drive_service():
    """Build a Google Drive v3 service client.

    Credential precedence (first available wins):
      1. GOOGLE_REFRESH_TOKEN + GOOGLE_CLIENT_ID + GOOGLE_CLIENT_SECRET (user OAuth)
      2. GOOGLE_CREDENTIALS_JSON (base64 service-account JSON) — the SAME
         variable the Sheets integration already uses (sheets_sync.py), so a
         single Render credential powers Drive backup AND Sheets with no new
         env var to configure.
      3. GOOGLE_APPLICATION_CREDENTIALS (service-account file path)

    CORRECTION 2026-08-02: this docstring used to claim "backups land in the
    service account's own Drive (its 15GB), self-contained, no user-Drive
    sharing needed". That is FALSE, and it produced a bad recommendation —
    "just delete the OAuth vars and fall through to the service account" —
    which would have replaced a backup that dies weekly with one that never
    works at all.

    Service accounts have NO Drive storage quota and cannot own files. Tier 2
    and 3 below therefore fail with `403 storageQuotaExceeded` on a personal
    Google account; they only work against a Workspace shared drive or via
    domain-wide delegation. The SAME credential works for Sheets
    (sheets_sync.py) because the spreadsheet is owned by a real user and
    merely shared with the service account — nothing is being created in
    storage the service account would have to own.

    Practical consequence: path 1 (user OAuth) is the only one that works
    here, and its refresh token expires every 7 days while the OAuth consent
    screen is External + Testing. Publish the consent screen to make it
    durable. Until then Drive is best-effort and Sheets is the durable tier
    (see app/core/durability.py).
    """
    _DRIVE_SCOPES = ["https://www.googleapis.com/auth/drive"]

    refresh_token = os.getenv("GOOGLE_REFRESH_TOKEN")
    client_id = os.getenv("GOOGLE_CLIENT_ID")
    client_secret = os.getenv("GOOGLE_CLIENT_SECRET")

    if all([refresh_token, client_id, client_secret]):
        creds = Credentials(
            token=None,
            refresh_token=refresh_token,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=client_id,
            client_secret=client_secret,
        )
        return build("drive", "v3", credentials=creds, cache_discovery=False)

    creds_b64 = os.getenv("GOOGLE_CREDENTIALS_JSON")
    if creds_b64:
        creds_dict = json.loads(base64.b64decode(creds_b64).decode("utf-8"))
        sa_creds = service_account.Credentials.from_service_account_info(
            creds_dict, scopes=_DRIVE_SCOPES
        )
        return build("drive", "v3", credentials=sa_creds, cache_discovery=False)

    creds_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "credentials.json")
    if os.path.exists(creds_path):
        sa_creds = service_account.Credentials.from_service_account_file(
            creds_path, scopes=_DRIVE_SCOPES
        )
        return build("drive", "v3", credentials=sa_creds, cache_discovery=False)

    raise ValueError(
        "No Google Drive credentials: set GOOGLE_REFRESH_TOKEN/GOOGLE_CLIENT_ID/"
        "GOOGLE_CLIENT_SECRET, or GOOGLE_CREDENTIALS_JSON, or "
        "GOOGLE_APPLICATION_CREDENTIALS."
    )

def _get_or_create_folder(service) -> str:
    """Return the Drive folder ID for OROVA_BACKUPS, creating it if absent."""
    query = f"name='{DRIVE_FOLDER}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
    results = service.files().list(q=query, fields="files(id, name)").execute()
    files = results.get("files", [])
    if files: return files[0]["id"]

    meta = {"name": DRIVE_FOLDER, "mimeType": "application/vnd.google-apps.folder"}
    folder = service.files().create(body=meta, fields="id").execute()
    logger.info(f"[Vault] Created Drive folder '{DRIVE_FOLDER}' → {folder['id']}")
    return folder["id"]

async def backup_database(force: bool = False) -> dict:
    """Hot-copy/upload in one worker that owns its scratch file until done.

    API and scheduler event loops can overlap. Cancellation of an awaiting
    coroutine must not remove a snapshot that its upload worker still reads.
    An unchanged database is not uploaded again unless `force` is set.
    """
    if force:
        return await asyncio.to_thread(_backup_database_sync, True)
    return await asyncio.to_thread(_backup_database_sync)


def _backup_database_sync(force: bool = False) -> dict:
    try:
        source = Path(DB_PATH).resolve()
        if not source.is_file():
            raise FileNotFoundError("Database source is unavailable")
        with TemporaryDirectory(prefix="orova-backup-") as scratch:
            snapshot = Path(scratch) / "snapshot.db"
            # Read-only source also prevents a missing-file race from creating
            # an empty DB and reporting it as a successful backup. backup()
            # preserves committed WAL pages; closing is separate from commit.
            with closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)) as src_con:
                with closing(sqlite3.connect(str(snapshot))) as dst_con:
                    with dst_con:
                        src_con.backup(dst_con)
                    _strip_client_leads(dst_con)     # after the copy has committed

            digest = hashlib.sha256(snapshot.read_bytes()).hexdigest()
            degraded = is_degraded()
            with _state_lock:
                unchanged = (digest == _state["last_sha256"] and not degraded)
            if unchanged and not force:
                # Drive already holds exactly this database. Record that the
                # backup is current so a pre-deploy check sees it as fresh.
                with _state_lock:
                    _state["last_verified_at"] = _now_iso()
                    _state["last_attempt_ok"] = True
                    filename = _state["last_filename"]
                return {"ok": True, "filename": filename, "unchanged": True}

            ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            prefix = DEGRADED_PREFIX if degraded else BACKUP_PREFIX
            filename = f"{prefix}{ts}.db"
            service = _get_drive_service()
            folder_id = _get_or_create_folder(service)
            file_meta = {"name": filename, "parents": [folder_id]}
            # An explicit stream lifetime closes the Google upload handle
            # before Windows removes this invocation's temporary directory.
            with snapshot.open("rb") as snapshot_stream:
                media = MediaIoBaseUpload(snapshot_stream, mimetype="application/octet-stream")
                service.files().create(body=file_meta, media_body=media, fields="id, name").execute()
            if degraded:
                logger.error(
                    f"[Vault] 🚨 Boot is DEGRADED, so this snapshot was saved as "
                    f"{filename} and will NOT be restored automatically. The last "
                    f"good {BACKUP_PREFIX}* backup is protected. Fix the restore, "
                    f"then /restore or redeploy.")
            else:
                logger.info(f"[Vault] Uploaded → {filename}")
            _prune_old_backups(service, folder_id)
        with _state_lock:
            _state["last_attempt_ok"] = True
            if not degraded:
                now = _now_iso()
                _state["last_ok_at"] = now
                _state["last_verified_at"] = now
                _state["last_sha256"] = digest
                _state["last_filename"] = filename
        return {"ok": True, "filename": filename, "degraded": degraded}
    except Exception as e:
        logger.error(f"[Vault] Backup failed: {e}")
        with _state_lock:
            _state["last_attempt_ok"] = False
        return {"ok": False, "error": str(e)}

def _strip_client_leads(con) -> None:
    """Take client lead details out of a snapshot before it is uploaded.

    Each lead that already has its own Drive file (ADR-0033) is removed, so a
    later delete of that file removes the person from Drive for good instead of
    leaving them in backups that are kept indefinitely. A lead whose copy
    failed stays in the snapshot until it is copied.
    """
    columns = {row[1] for row in con.execute("PRAGMA table_info(client_leads)")}
    if "durable_at" not in columns:
        return
    con.execute("PRAGMA journal_mode=DELETE")
    removed = con.execute("DELETE FROM client_leads WHERE durable_at != ''").rowcount
    con.commit()
    if removed:
        con.execute("VACUUM")          # or the text stays in the file's free pages


def client_rows_in_backups() -> list[dict]:
    """Read-only check of every database backup in Drive, the bin included:
    how many client lead rows each still holds. Counts only, no lead details."""
    service = _get_drive_service()
    folder_id = _get_or_create_folder(service)
    files, token = [], None
    while True:
        page = service.files().list(
            q=f"'{folder_id}' in parents", pageSize=1000, pageToken=token,
            fields="nextPageToken, files(id, name, trashed)").execute()
        files += page.get("files", [])
        token = page.get("nextPageToken")
        if not token:
            break
    out = []
    with TemporaryDirectory(prefix="orova-check-") as scratch:
        for f in sorted(files, key=lambda f: f["name"]):
            if not f["name"].endswith(".db"):
                continue
            path = Path(scratch) / "check.db"
            rows = None                                  # None = could not be read
            try:
                path.write_bytes(service.files().get_media(fileId=f["id"]).execute())
                with closing(sqlite3.connect(str(path))) as con:
                    has = con.execute("SELECT 1 FROM sqlite_master WHERE name='client_leads'"
                                      ).fetchone()
                    rows = (con.execute("SELECT COUNT(*) FROM client_leads WHERE is_demo = 0"
                                        ).fetchone()[0] if has else 0)
            except Exception as e:
                logger.warning(f"[Vault] Could not check {f['name']}: {type(e).__name__}")
            out.append({"name": f["name"], "trashed": bool(f.get("trashed")),
                        "client_rows": rows})
    return out


def _prune_old_backups(service, folder_id: str):
    # Preserve historical fallbacks by default, especially during incomplete
    # recovery. Retention is an explicit owner choice, never a permanent delete.
    if os.getenv("BACKUP_PRUNE_ENABLED", "0").strip() != "1":
        return
    query = f"'{folder_id}' in parents and name contains '{BACKUP_PREFIX}' and trashed=false"
    results = service.files().list(q=query, orderBy="createdTime asc", fields="files(id, name)").execute()
    files = results.get("files", [])
    if len(files) > KEEP_N:
        for f in files[:-KEEP_N]:
            service.files().update(fileId=f["id"], body={"trashed": True}).execute()
            logger.info(f"[Vault] Moved old backup to Trash: {f['name']}")

def _sqlite_ok(path: Path) -> bool:
    """True only if `path` is a well-formed SQLite database.

    A corrupt snapshot that passes as 'downloaded' but is malformed took the
    whole service down with exit 3 on 2026-07-13 (startup opened it, SQLite
    raised 'database disk image is malformed', the lifespan died). We now
    validate every snapshot with an integrity check before adopting it."""
    try:
        con = sqlite3.connect(str(path))
        try:
            row = con.execute("PRAGMA integrity_check").fetchone()
            return bool(row) and row[0] == "ok"
        finally:
            con.close()
    except Exception:
        return False


def _prepare_db_for_swap(db_path: Path):
    """Make it safe to overwrite the live DB file with a restored snapshot.

    Two hazards, both root causes of the 2026-07-13 'database disk image is
    malformed' crash: (1) the live connection pool holds WAL locks and would
    checkpoint stale pages onto the new file when closed, and (2) the empty
    DB's `-wal`/`-shm` sidecars, if left in place, mismatch the swapped-in main
    file. So we close the pool first, keep a pre-restore copy, then delete the
    main DB *and* its sidecars — leaving a clean slate for the snapshot."""
    try:
        from app.core.database import DatabaseManager
        DatabaseManager._close_all_connections()
    except Exception as e:
        logger.warning(f"[Vault] Could not close DB connections before swap: {e}")
    if db_path.exists():
        try:
            shutil.copy2(db_path, db_path.with_name("nova_pre_restore.db"))
        except Exception as e:
            logger.warning(f"[Vault] Could not stash pre-restore copy: {e}")
    for p in (db_path, Path(str(db_path) + "-wal"), Path(str(db_path) + "-shm")):
        try:
            if p.exists():
                p.unlink()
        except Exception as e:
            logger.warning(f"[Vault] Could not remove {p.name} before swap: {e}")


async def restore_latest() -> dict:
    """[P6] Pull the latest VALID snapshot from Drive (Recovery Path).

    Downloads snapshots newest-first and validates each before adopting it, so a
    corrupt newest snapshot neither overwrites the live DB nor crashes startup —
    it is skipped in favour of an older good one. Returns ok=False only when NO
    snapshot is valid, so the caller falls back to Sheets."""
    try:
        try:
            service = await asyncio.to_thread(_get_drive_service)
        except ValueError as e:
            # Drive is not configured at all: nothing exists to protect.
            return {"ok": False, "error": str(e), "protect": False}

        # Retry the listing: a single network blip at boot used to send the
        # deploy to the leads-only Sheets fallback with backups sitting intact.
        files = None
        last_err = None
        for attempt in range(1, RESTORE_ATTEMPTS + 1):
            try:
                folder_id = await asyncio.to_thread(_get_or_create_folder, service)
                query = f"'{folder_id}' in parents and name contains '{BACKUP_PREFIX}' and trashed=false"
                results = await asyncio.to_thread(
                    lambda: service.files().list(q=query, orderBy="createdTime desc", pageSize=10, fields="files(id, name)").execute()
                )
                files = results.get("files", [])
                break
            except Exception as e:
                last_err = e
                logger.warning(f"[Vault] Listing backups failed (attempt {attempt}/{RESTORE_ATTEMPTS}): {e}")
                if attempt < RESTORE_ATTEMPTS:
                    await asyncio.sleep(RESTORE_RETRY_DELAY_S * attempt)
        if files is None:
            # Drive is configured but unreachable: backups may well exist.
            return {"ok": False, "error": f"Drive unreachable: {last_err}", "protect": True}
        if not files: return {"ok": False, "error": "No backups found.", "protect": False}

        db_path = Path(DB_PATH)  # DB_PATH is a str — pathlib calls on it crash the restore
        incoming = db_path.with_name("nova_restore_incoming.db")
        corrupt = 0
        for latest in files:
            try:
                request = service.files().get_media(fileId=latest["id"])
                buf = io.BytesIO()
                downloader = MediaIoBaseDownload(buf, request)
                done = False
                while not done:
                    _, done = await asyncio.to_thread(downloader.next_chunk)

                # Validate on a scratch file BEFORE touching the live DB.
                data = buf.getvalue()
                incoming.write_bytes(data)
                if not _sqlite_ok(incoming):
                    corrupt += 1
                    logger.warning(f"[Vault] Snapshot {latest['name']} failed integrity check — skipping.")
                    continue

                # Valid: close the pool + clear stale sidecars, then write the
                # snapshot as a clean standalone DB. Caller re-inits the pool.
                _prepare_db_for_swap(db_path)
                db_path.write_bytes(data)
                # This database IS the newest backup: no need to re-upload it,
                # and the boot is healthy again.
                with _state_lock:
                    _state["degraded"] = None
                    _state["last_sha256"] = hashlib.sha256(data).hexdigest()
                    _state["last_filename"] = latest["name"]
                    _state["last_verified_at"] = _now_iso()
                msg = f"[Vault] Restored from {latest['name']}"
                if corrupt:
                    msg += f" (skipped {corrupt} corrupt)"
                logger.info(msg)
                return {"ok": True, "filename": latest["name"], "skipped_corrupt": corrupt}
            except Exception as inner:
                corrupt += 1
                logger.warning(f"[Vault] Snapshot {latest.get('name')} restore attempt failed: {inner}")
            finally:
                try:
                    incoming.unlink()
                except FileNotFoundError:
                    pass

        return {"ok": False, "error": f"no valid snapshot ({corrupt} corrupt of {len(files)})",
                "protect": True}
    except Exception as e:
        logger.error(f"[Vault] Restore failed: {e}")
        return {"ok": False, "error": str(e), "protect": True}

