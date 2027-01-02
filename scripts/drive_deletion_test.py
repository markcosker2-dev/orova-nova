#!/usr/bin/env python3
"""Real Google Drive test of client lead storage and deletion (ADR-0033).

Uses made-up people and two new folders whose names start with
OROVA_DELETION_TEST_. It runs Nova's own save, backup, restore and delete code
against them, checks what Drive really holds after each step, then removes the
two folders. It never reads or writes OROVA_BACKUPS or OROVA_CLIENT_LEADS, and
sends nothing to Telegram, Meta or anyone else.

    python scripts/drive_deletion_test.py          # run and clean up
    python scripts/drive_deletion_test.py --keep   # leave the test folders to look at

Needs GOOGLE_REFRESH_TOKEN, GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET, from the
environment or `.env` (only those three lines are read). Exit 0 = all passed.
"""
from __future__ import annotations

import asyncio
import io
import logging
import os
import shutil
import sqlite3
import sys
import tempfile
import time
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PREFIX = "OROVA_DELETION_TEST_"
KEYS = ("GOOGLE_REFRESH_TOKEN", "GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET")
CLIENT = 900001
PEOPLE = {"jordan": ("Jordan Madeup", "206-555-0101", "jordan.madeup@example.com"),
          "casey": ("Casey Invented", "206-555-0102", "casey.invented@example.com")}
MARKS = {k: [v[0].encode(), v[2].encode(), v[1].replace("-", "").encode()]
         for k, v in PEOPLE.items()}


def load_credentials() -> list[str]:
    """Only the three Drive values are taken from `.env`. Returns the missing ones."""
    env_file = ROOT / ".env"
    if env_file.is_file():
        for line in env_file.read_text(encoding="utf-8-sig").splitlines():
            name, sep, value = line.strip().partition("=")
            if sep and name in KEYS and not os.getenv(name):
                os.environ[name] = value.strip().strip("\"'")
    return [k for k in KEYS if not os.getenv(k)]


def listing(service, folder: str) -> list[dict]:
    """Everything in a folder, the bin included."""
    found, token = [], None
    while True:
        page = service.files().list(
            q=f"'{folder}' in parents", pageSize=1000, pageToken=token,
            fields="nextPageToken, files(id, name, trashed)").execute()
        found += page.get("files", [])
        token = page.get("nextPageToken")
        if not token:
            return found


def folders_named(service, name: str) -> list[str]:
    q = f"name='{name}' and mimeType='application/vnd.google-apps.folder'"
    return [f["id"] for f in service.files().list(q=q, fields="files(id)").execute()["files"]]


def gone(service, file_id: str) -> bool:
    """True only if Drive answers "not found": not merely in the bin."""
    try:
        service.files().get(fileId=file_id, fields="id").execute()
    except Exception as e:
        return getattr(getattr(e, "resp", None), "status", None) == 404
    return False


def run(service, stamp: str, keep: bool = False, wait: float = 30, out=print) -> bool:
    """The test itself. The caller has set a throwaway DATA_DIR."""
    from app.client_engine import durable, pipeline, store
    from app.client_engine.config import ClientConfig
    from app.core.database import DB_PATH, DatabaseManager
    from app.skills import vault_skill

    names = {"leads": f"{PREFIX}{stamp}_leads", "backups": f"{PREFIX}{stamp}_backups"}
    durable.FOLDER, vault_skill.DRIVE_FOLDER = names["leads"], names["backups"]
    vault_skill._get_drive_service = lambda: service
    vault_skill._state["last_sha256"] = None
    os.environ.pop("BACKUP_PRUNE_ENABLED", None)
    failures: list[str] = []
    suppressed: set[str] = set()

    async def no(_value):
        return False

    async def add(value, _reason):
        suppressed.add(value)
        return True

    async def quiet(_text):
        return None

    DatabaseManager.init_db()
    deps = pipeline.Deps(query=store.default_query(), is_suppressed=no, add_suppression=add,
                         is_email_suppressed=no, add_email_suppression=add, notify=quiet,
                         approval_gate=None, copy=durable.DriveCopy())
    asyncio.run(store.ensure_tables(deps.query))
    cfg = ClientConfig(client_id=CLIENT, business_name="Made-up Remodeling")

    def check(ok, text):
        out(f"  [{'PASS' if ok else 'FAIL'}] {text}")
        if not ok:
            failures.append(text)

    def until(test) -> bool:
        """Drive search can lag a few seconds behind a write."""
        end = time.monotonic() + wait
        while not test():
            if time.monotonic() >= end:
                return False
            time.sleep(2)
        return True

    def one(kind: str) -> str:
        ids = folders_named(service, names[kind])
        return ids[0] if ids else ""

    def files(kind: str) -> list[dict]:
        folder = one(kind)
        return listing(service, folder) if folder else []

    def holds(file_id: str, who: str) -> bool:
        raw = service.files().get_media(fileId=file_id).execute()
        return any(mark in raw for mark in MARKS[who])

    def anywhere(who: str) -> list[str]:
        return [f["name"] for kind in names for f in files(kind) if holds(f["id"], who)]

    def stored() -> list[dict]:
        return asyncio.run(store.leads_for_client(deps.query, CLIENT))

    def wipe():
        """What a Render restart does to the local database."""
        for lead in stored():
            asyncio.run(store.remove_lead(deps.query, lead["id"]))

    def restore():
        return asyncio.run(pipeline.restore_from_copy(deps))

    def lead_file(lead) -> str:
        return f"lead_{durable.record_key(lead['intake_key'])}.json"

    try:
        out(f"Test folders: {names['leads']} and {names['backups']}")

        out("1. Two made-up leads are stored")
        ids = {}
        for who, (name, phone, email) in PEOPLE.items():
            result = asyncio.run(pipeline.process_lead(
                deps, cfg, intake_key=f"drivetest:{stamp}:{who}", consent=[],
                answers={"full_name": name, "phone_number": phone, "email": email}))
            check(result.get("durable") is True, f"{who}: Drive accepted the copy")
            ids[who] = result["lead"]["id"] if result.get("lead") else 0
        want = {lead_file(lead) for lead in stored()}
        check(until(lambda: want <= {f["name"] for f in files("leads")}),
              "both lead files are in Drive")
        jordan = next(lead for lead in stored() if lead["id"] == ids["jordan"])
        jordan_file = next((f["id"] for f in files("leads") if f["name"] == lead_file(jordan)), "")

        out("2. A database backup is uploaded")
        check(vault_skill._backup_database_sync(force=True).get("ok") is True, "backup uploaded")
        check(until(lambda: any(f["name"].endswith(".db") for f in files("backups"))),
              "backup is in Drive")
        check(not any(holds(f["id"], who) for f in files("backups") for who in PEOPLE),
              "the backup holds no lead details")

        out("3. The local database is wiped, then restored from Drive")
        wipe()
        restore()
        check(sorted(lead["full_name"] for lead in stored())
              == sorted(p[0] for p in PEOPLE.values()), "both leads came back")

        out("4. An old-style backup that still holds the leads is put in the test folder")
        from googleapiclient.http import MediaIoBaseUpload
        with closing(sqlite3.connect(DB_PATH)) as con:
            con.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        old = service.files().create(
            body={"name": "nova_backup_old_style.db", "parents": [one("backups")]},
            media_body=MediaIoBaseUpload(io.BytesIO(Path(DB_PATH).read_bytes()),
                                         mimetype="application/octet-stream"),
            fields="id").execute()["id"]
        check(until(lambda: any((b["client_rows"] or 0) > 0
                                for b in vault_skill.client_rows_in_backups())),
              "the backup check reports it")

        out("5. One lead is deleted")
        jordan_id = next(l["id"] for l in stored() if l["full_name"] == PEOPLE["jordan"][0])
        result = asyncio.run(pipeline.delete_lead(deps, CLIENT, jordan_id, "drive test"))
        check(result.get("copy_removed") is True, "Nova reports the Drive copy removed")
        check(bool(jordan_file) and gone(service, jordan_file),
              "Drive says the file does not exist (not in the bin)")
        check(until(lambda: anywhere("jordan") == ["nova_backup_old_style.db"]),
              "only the old-style backup still holds that person (expected)")
        check(bool(anywhere("casey")), "the other lead is still there")

        out("6. Wiped and restored again")
        wipe()
        restore()
        check([lead["full_name"] for lead in stored()] == [PEOPLE["casey"][0]],
              "the deleted lead did not come back")

        out("7. End of agreement: delete all of that client's leads")
        result = asyncio.run(pipeline.delete_client_leads(deps, CLIENT, "drive test"))
        check(result == {"deleted": 1, "not_yet_removed_from_drive": 0}, "all removed")
        wipe()
        restore()
        check(not stored(), "nothing comes back")

        out("8. The old-style backup is removed by hand")
        service.files().delete(fileId=old).execute()
        check(gone(service, old), "Drive says it does not exist")
        check(until(lambda: not any(b["client_rows"] for b in
                                    vault_skill.client_rows_in_backups())),
              "the backup check is clean")
        check(until(lambda: not anywhere("jordan") and not anywhere("casey")),
              "no file in either test folder holds either person, the bin included")
    except Exception as e:
        check(False, f"stopped early: {type(e).__name__}: {e}")
    finally:
        if keep:
            out("Test folders kept. Delete them in Drive when done.")
        else:
            for name in names.values():
                for folder in folders_named(service, name):
                    if name.startswith(PREFIX):
                        service.files().delete(fileId=folder).execute()
            out("Test folders removed.")
    out(f"\n{'ALL PASSED' if not failures else f'{len(failures)} FAILED'}")
    return not failures


def main() -> int:
    missing = load_credentials()
    if missing:
        print("Missing: " + ", ".join(missing) + ". Put them in .env and run again.")
        return 2
    scratch = tempfile.mkdtemp(prefix="orova-drivetest-")
    for name in list(os.environ):
        if name.startswith(("TELEGRAM", "META_", "RETELL", "REDIS")):
            os.environ.pop(name)
    os.environ.pop("DATABASE_URL", None)
    os.environ.update(DATA_DIR=scratch, PYTHON_DOTENV_DISABLED="1", ZERO_BUDGET_MODE="1",
                      CALLS_AUTOPILOT="0")
    sys.path.insert(0, str(ROOT))
    logging.disable(logging.CRITICAL)
    try:
        from app.skills.vault_skill import _get_drive_service
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        return 0 if run(_get_drive_service(), stamp, keep="--keep" in sys.argv) else 1
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
