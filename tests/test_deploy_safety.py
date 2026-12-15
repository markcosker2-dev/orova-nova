"""Deploy safety (2026-12-10): a Nova redeploy must not lose data.

Covers the three guards added together:
  * backups skip an unchanged DB but stay "verified" (hourly cadence is cheap),
  * a boot that failed to restore Drive is DEGRADED and uploads under a prefix
    the restore never reads, so a thin DB can't replace the good backup,
  * the restore retries Drive and says whether a backup may need protecting,
plus the public /health backup field, the pre-merge check and build filters.
"""
import asyncio
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import MagicMock, patch

import re

import pytest

from app.skills import vault_skill

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def _fresh_state(monkeypatch):
    for k in list(vault_skill._state):
        monkeypatch.setitem(vault_skill._state, k, None)
    monkeypatch.setattr(vault_skill, "RESTORE_RETRY_DELAY_S", 0)
    yield


def _make_db(path: Path, rows: int = 1) -> Path:
    con = sqlite3.connect(str(path))
    con.execute("CREATE TABLE IF NOT EXISTS leads (id INTEGER PRIMARY KEY, business TEXT)")
    for i in range(rows):
        con.execute("INSERT INTO leads (business) VALUES (?)", (f"b{i}",))
    con.commit()
    con.close()
    return path


def _run_backup(monkeypatch, db: Path, force=False):
    monkeypatch.setattr(vault_skill, "DB_PATH", str(db))
    service = MagicMock()
    with patch.object(vault_skill, "_get_drive_service", return_value=service), \
         patch.object(vault_skill, "_get_or_create_folder", return_value="f"), \
         patch.object(vault_skill, "MediaIoBaseUpload", MagicMock(), create=True):
        res = vault_skill._backup_database_sync(force)
    uploads = [c.kwargs["body"]["name"] for c in service.files.return_value.create.call_args_list]
    return res, uploads


def test_unchanged_db_is_not_reuploaded_but_counts_as_verified(monkeypatch, tmp_path):
    db = _make_db(tmp_path / "nova.db")
    res1, up1 = _run_backup(monkeypatch, db)
    assert res1["ok"] and len(up1) == 1 and up1[0].startswith(vault_skill.BACKUP_PREFIX)
    vault_skill._state["last_verified_at"] = None
    res2, up2 = _run_backup(monkeypatch, db)
    assert res2["ok"] and res2.get("unchanged") and up2 == []
    assert vault_skill.backup_status()["last_verified_at"]


def test_changed_db_and_force_both_upload(monkeypatch, tmp_path):
    db = _make_db(tmp_path / "nova.db")
    _run_backup(monkeypatch, db)
    _make_db(db, rows=1)  # one more row
    _, up = _run_backup(monkeypatch, db)
    assert len(up) == 1
    _, up_forced = _run_backup(monkeypatch, db, force=True)
    assert len(up_forced) == 1


def test_degraded_boot_never_writes_a_restorable_backup(monkeypatch, tmp_path):
    db = _make_db(tmp_path / "nova.db", rows=0)
    vault_skill.set_degraded("Drive unreachable")
    res, up = _run_backup(monkeypatch, db)
    assert res["ok"] and res["degraded"]
    assert up[0].startswith(vault_skill.DEGRADED_PREFIX)
    assert not up[0].startswith(vault_skill.BACKUP_PREFIX)
    st = vault_skill.backup_status()
    assert st["degraded"] is True and st["last_ok_at"] is None  # never reported as fresh


def test_failed_backup_is_reported(monkeypatch, tmp_path):
    monkeypatch.setattr(vault_skill, "DB_PATH", str(tmp_path / "missing.db"))
    res = vault_skill._backup_database_sync()
    assert res["ok"] is False
    assert vault_skill.backup_status()["last_attempt_ok"] is False


# ── restore ──────────────────────────────────────────────────────────────

def _valid_bytes(tmp_path) -> bytes:
    return _make_db(tmp_path / "snap.db").read_bytes()


class _Downloader:
    payload = b""

    def __init__(self, buf, request):
        self.buf = buf

    def next_chunk(self):
        self.buf.write(_Downloader.payload)
        return None, True


def _restore(monkeypatch, tmp_path, service):
    db = _make_db(tmp_path / "live.db", rows=0)
    monkeypatch.setattr(vault_skill, "DB_PATH", str(db))
    with patch.object(vault_skill, "_get_drive_service", return_value=service), \
         patch.object(vault_skill, "_get_or_create_folder", return_value="f"), \
         patch.object(vault_skill, "MediaIoBaseDownload", _Downloader, create=True), \
         patch.object(vault_skill, "_prepare_db_for_swap", lambda p: None):
        return asyncio.run(vault_skill.restore_latest())


def test_restore_retries_a_transient_drive_error(monkeypatch, tmp_path):
    _Downloader.payload = _valid_bytes(tmp_path)
    service = MagicMock()
    service.files.return_value.list.return_value.execute.side_effect = [
        ConnectionError("blip"), {"files": [{"id": "1", "name": "nova_backup_x.db"}]}]
    vault_skill.set_degraded("old")
    res = _restore(monkeypatch, tmp_path, service)
    assert res["ok"] is True
    assert vault_skill.is_degraded() is False  # a good restore heals the boot


def test_restore_unreachable_drive_asks_to_protect(monkeypatch, tmp_path):
    service = MagicMock()
    service.files.return_value.list.return_value.execute.side_effect = ConnectionError("down")
    res = _restore(monkeypatch, tmp_path, service)
    assert res["ok"] is False and res["protect"] is True
    assert service.files.return_value.list.return_value.execute.call_count == vault_skill.RESTORE_ATTEMPTS


def test_restore_with_no_backups_or_no_drive_needs_no_protection(monkeypatch, tmp_path):
    service = MagicMock()
    service.files.return_value.list.return_value.execute.return_value = {"files": []}
    assert _restore(monkeypatch, tmp_path, service)["protect"] is False
    with patch.object(vault_skill, "_get_drive_service", side_effect=ValueError("No Google Drive credentials")):
        res = asyncio.run(vault_skill.restore_latest())
    assert res["protect"] is False


def test_restore_all_corrupt_asks_to_protect(monkeypatch, tmp_path):
    _Downloader.payload = b"not a database"
    service = MagicMock()
    service.files.return_value.list.return_value.execute.return_value = {
        "files": [{"id": "1", "name": "nova_backup_x.db"}]}
    res = _restore(monkeypatch, tmp_path, service)
    assert res["ok"] is False and res["protect"] is True


# ── public health + pre-merge check ──────────────────────────────────────

def test_health_reports_backup_and_degrades_status(monkeypatch):
    from fastapi.testclient import TestClient
    import app.main as main_module
    client = TestClient(main_module.app)
    vault_skill._state["last_ok_at"] = "2026-12-10T10:00:00Z"
    body = client.get("/health").json()
    assert body["backup"]["last_ok_at"] == "2026-12-10T10:00:00Z"
    assert "last_sha256" not in body["backup"] and "error" not in body["backup"]
    vault_skill.set_degraded("x")
    body = client.get("/health").json()
    assert body["backup"]["degraded"] is True and body["status"] != "Operational"


def _check():
    import importlib.util
    spec = importlib.util.spec_from_file_location("predeploy_check", ROOT / "scripts" / "predeploy_check.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


NOW = datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc)


def _stamp(minutes_ago):
    return (NOW - timedelta(minutes=minutes_ago)).strftime("%Y-%m-%dT%H:%M:%SZ")


@pytest.mark.parametrize("backup,code", [
    ({"last_verified_at": _stamp(20), "last_attempt_ok": True, "degraded": False}, 0),
    ({"last_verified_at": _stamp(200), "last_attempt_ok": True, "degraded": False}, 1),
    ({"last_verified_at": _stamp(5), "last_attempt_ok": True, "degraded": True}, 1),
    ({"last_verified_at": _stamp(5), "last_attempt_ok": False, "degraded": False}, 1),
    ({"last_verified_at": None, "last_ok_at": None, "degraded": False}, 1),
    (None, 2),
])
def test_predeploy_check_decisions(backup, code):
    health = {"status": "Operational"}
    if backup is not None:
        health["backup"] = backup
    assert _check().evaluate(health, 90, now=NOW)[0] == code


# ── build filters ────────────────────────────────────────────────────────

def _quoted_list_after(path: Path, key: str) -> list:
    # PyYAML is not a dependency, so read the simple `- "glob"` list that
    # follows `key:` until the first line that is not a list item.
    lines = path.read_text().splitlines()
    start = next(i for i, ln in enumerate(lines) if ln.strip() == key + ":")
    items = []
    for ln in lines[start + 1:]:
        m = re.match(r'\s*- "([^"]+)"\s*$', ln)
        if not m:
            break
        items.append(m.group(1))
    return items


def _render_ignored():
    return _quoted_list_after(ROOT / "render.yaml", "ignoredPaths")


def test_build_filter_lists_match_and_keep_runtime_files_deploying():
    workflow = _quoted_list_after(ROOT / ".github/workflows/render-deploy.yml", "paths-ignore")
    assert workflow and workflow == _render_ignored()

    def to_regex(glob):
        # Render/GitHub glob subset: ** = any dirs, * and ? stop at "/".
        out, i = "", 0
        while i < len(glob):
            if glob.startswith("**/", i):
                out, i = out + "(?:.*/)?", i + 3
            elif glob.startswith("**", i):
                out, i = out + ".*", i + 2
            elif glob[i] == "*":
                out, i = out + "[^/]*", i + 1
            elif glob[i] == "?":
                out, i = out + "[^/]", i + 1
            else:
                out, i = out + re.escape(glob[i]), i + 1
        return re.compile(out + r"\Z")

    def ignored(path):
        return any(to_regex(g).match(path) for g in _render_ignored())

    for runtime in ("app/main.py", "social/lead_magnet/checklist.pdf", "Dockerfile",
                    "requirements.txt", "knowledge/facts.json", "mission-control/index.html",
                    "render.yaml", "social/_assets/orova_logo_small.png"):
        assert not ignored(runtime), runtime
    for docs in ("vault/10-brain/active-context.md", "README.md", "tests/test_x.py",
                 "social/reel_10_four_leaks/reel.mp4", "social/CAPTIONS.txt",
                 ".claude/skills/x/SKILL.md"):
        assert ignored(docs), docs


def test_failed_restore_branch_marks_boot_degraded_before_sheets():
    # Wiring check (never run lifespan: it registers a webhook and starts jobs).
    import ast
    import inspect
    import app.main as main_module
    src = inspect.getsource(main_module.lifespan)
    tree = ast.parse(src)
    failed = [n for n in ast.walk(tree) if isinstance(n, ast.If)
              and ast.unparse(n.test) == "not restored_ok"]
    assert len(failed) == 1
    body = ast.unparse(failed[0])
    assert "set_degraded(" in body and 'restore_res.get(\'protect\', True)' in body
    assert body.index("set_degraded(") < body.index("restore_leads_from_sheets()")


# ── One backup per hour (2026-12-15) ──────────────────────────────────────
# From the 10 Dec deploy, both app.main's vault_scheduler_loop and the
# worker's Lane 5 ran the Drive backup hourly, so Drive got two copies an
# hour. Lane 5 is now the only timer, and overlapping calls are serialised.

def test_only_the_worker_lane_schedules_backups():
    import schedule
    import app.main as main
    from app import worker

    assert not hasattr(vault_skill, "vault_scheduler_loop")
    assert not hasattr(main, "vault_scheduler_loop")
    backup_jobs = [j for j in schedule.jobs
                   if getattr(j.job_func, "args", ())
                   and getattr(j.job_func.args[0], "__name__", "") == "cloud_backup_job"]
    assert len(backup_jobs) == 1
    assert worker.cloud_backup_job.__name__ == "cloud_backup_job"


def test_overlapping_backups_of_the_same_db_upload_once(monkeypatch, tmp_path):
    import threading
    import time

    db = _make_db(tmp_path / "nova.db")
    monkeypatch.setattr(vault_skill, "DB_PATH", str(db))
    service = MagicMock()
    # A slow upload widens the window in which a second caller could hash the
    # same database before the first one records it.
    service.files.return_value.create.return_value.execute.side_effect = (
        lambda: time.sleep(0.3) or {"id": "x"})
    results = []
    with patch.object(vault_skill, "_get_drive_service", return_value=service), \
         patch.object(vault_skill, "_get_or_create_folder", return_value="f"), \
         patch.object(vault_skill, "MediaIoBaseUpload", MagicMock(), create=True):
        threads = [threading.Thread(target=lambda: results.append(
            vault_skill._backup_database_sync())) for _ in range(2)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
    assert all(r["ok"] for r in results)
    assert service.files.return_value.create.call_count == 1
    assert sum(1 for r in results if r.get("unchanged")) == 1
