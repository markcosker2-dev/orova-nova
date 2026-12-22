"""List (and optionally bin) the extra Drive backups from the double timer.

From the 10 Dec 2026 deploy until the fix, Nova saved two nova_backup_*.db
files to Drive each hour, seconds apart. This finds every pair that is less
than DUP_WINDOW_S apart and keeps the LATER file of each pair (it holds the
newer data). The newest backup is never touched.

Dry run by default: it only prints what it would do.

    python scripts/find_duplicate_backups.py            # list only
    python scripts/find_duplicate_backups.py --trash    # move extras to the Drive bin

--trash moves files to the Drive bin, never deletes them: they can be restored
from the bin for 30 days. It needs the same Drive credentials Nova uses
(GOOGLE_REFRESH_TOKEN, GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET in the env).
"""
import argparse
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

DUP_WINDOW_S = 90


def _stamp(name: str, prefix: str):
    try:
        return datetime.strptime(name[len(prefix):len(prefix) + 16], "%Y%m%dT%H%M%SZ")
    except ValueError:
        return None


def find_extras(files: list[dict], prefix: str, window_s: int = DUP_WINDOW_S) -> list[dict]:
    """Return the earlier file of each pair saved within window_s of the next."""
    dated = sorted(((_stamp(f["name"], prefix), f) for f in files
                    if f["name"].startswith(prefix)), key=lambda x: (x[0] is None, x[0]))
    dated = [(t, f) for t, f in dated if t is not None]
    extras = []
    for (t1, f1), (t2, _f2) in zip(dated, dated[1:]):
        if (t2 - t1).total_seconds() <= window_s:
            extras.append(f1)
    newest = dated[-1][1]["id"] if dated else None
    return [f for f in extras if f["id"] != newest]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--trash", action="store_true",
                    help="move the extra copies to the Drive bin (default: list only)")
    args = ap.parse_args()

    from app.skills.vault_skill import BACKUP_PREFIX, _get_drive_service, _get_or_create_folder
    service = _get_drive_service()
    folder_id = _get_or_create_folder(service)
    query = f"'{folder_id}' in parents and name contains '{BACKUP_PREFIX}' and trashed=false"
    files, token = [], None
    while True:
        res = service.files().list(q=query, fields="nextPageToken, files(id, name, size)",
                                   pageSize=1000, pageToken=token).execute()
        files += res.get("files", [])
        token = res.get("nextPageToken")
        if not token:
            break

    extras = find_extras(files, BACKUP_PREFIX)
    total_mb = sum(int(f.get("size") or 0) for f in extras) / 1e6
    for f in extras:
        print(("BIN   " if args.trash else "WOULD BIN ") + f["name"])
    print(f"{len(extras)} extra copies of {len(files)} backups, {total_mb:.1f} MB.")
    if not args.trash:
        print("Dry run: nothing changed. Re-run with --trash to move them to the Drive bin.")
        return 0
    for f in extras:
        service.files().update(fileId=f["id"], body={"trashed": True}).execute()
    print("Done. They stay restorable from the Drive bin for 30 days.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
